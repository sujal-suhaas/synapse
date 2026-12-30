"""Read-only CPU comparison. No operator paths, raw traces or checkpoint loads."""

from pathlib import Path
from typing import Any, ClassVar, Literal

from pydantic import Field, field_validator

from synapse.api.models import Strict
from synapse.core.jobs.domain import Fault
from synapse.datasets.artifacts import verify_inventory
from synapse.reinforcement.curriculum import score
from synapse.reinforcement.curriculum.trials import Trial
from synapse.storage.policy import latest, read, results


class Update(Strict):
    episodes: int
    captures: int
    reward: float
    duration: float
    rate: float
    policy_loss: float
    value_loss: float
    entropy: float
    kl: float
    grad: float
    variance: float | None


class Arm(Strict):
    arm: Literal["A", "B", "C"]
    profile: Literal["full", "outcome", "no_damage"]
    seed: Literal[17, 29, 43]
    examples: int
    steps: int
    wins: int
    deaths: int
    updates: list[Update]


class Gate(Strict):
    wins: list[int]
    reasons: list[str] = Field(max_length=9)
    allowed: ClassVar[tuple[str, ...]] = (
        "success",
        "visibility",
        "side",
        "prerequisite",
        "retention",
        "path",
        "resources",
        "exposure",
    )

    @field_validator("reasons")
    @classmethod
    def safe(cls, values: list[str]) -> list[str]:
        if not set(values) <= set(cls.allowed):
            raise ValueError("unknown reason")
        return values

    sides: list[list[int]]
    bounds: list[tuple[float, float]]
    ratios: list[float | None]


class Study(Strict):
    complete: bool
    arms: list[Arm]
    gates: list[Gate]


def summary(data: dict[str, Any]) -> Update:
    episodes = data["episodes"]
    n = len(episodes)
    if (
        not n
        or sum(e["steps"] for e in episodes) != 1024
        or any(sum(c[3] for c in e["credits"]) != e["cents"] for e in episodes)
    ):
        raise ValueError("invalid ledger")
    return Update(
        episodes=n,
        captures=sum(e["outcome"] == "captured" for e in episodes),
        reward=sum(e["cents"] for e in episodes) / (100 * n),
        duration=64 / n,
        **{
            key: data[key]
            for key in ("rate", "policy_loss", "value_loss", "entropy", "kl", "grad", "variance")
        },
    )


def study(root: Path) -> Study | None:
    try:
        folder = latest(root)
    except FileNotFoundError:
        return None
    except (Fault, ValueError, OSError) as exc:
        raise Fault("output_mismatch", 409) from exc
    try:
        complete = (folder / "complete.json").exists()
        entries = results(folder) if complete else []
        arms = []
        for i, (arm, seed, profile) in enumerate(read(folder / "manifest.json")["arms"]):
            path = folder / f"result-{i}.json"
            if not complete and not path.exists():
                break
            entry = entries[i] if complete else read(path)
            wins = entry["score"]["wins"]
            steps = 0 if arm == "B" else 4096
            if (
                entry["key"] != f"{arm}-{seed}-{profile}"
                or entry["interactions"] != steps
                or len(entry["updates"]) * 1024 != steps
                or len(wins) != 32
                or any(v not in (0, 1) for v in wins)
            ):
                raise ValueError("arm mismatch")
            arms.append(
                Arm(
                    arm=arm,
                    profile=profile,
                    seed=seed,
                    examples=entry["examples"],
                    steps=steps,
                    wins=sum(wins),
                    deaths=entry["score"]["deaths"],
                    updates=[summary(u) for u in entry["updates"]],
                )
            )
        gates = []
        references: list[int] = []
        if not complete or not (folder / "gates.json").exists():
            return Study(complete=complete, arms=arms, gates=[])
        verify_inventory(
            folder, tuple(f"level-{i}.json" for i in range(1, 9)), read(folder / "gates.json")
        )
        for level in range(1, 9):
            file = folder / f"level-{level}.json"
            gate = read(file)
            if (
                gate["candidate"] != entries[2]["snapshot"]
                or gate["level"] != level
                or gate["action"] != "evaluate"
            ):
                raise ValueError("candidate mismatch")
            scores = [score(level, i, [Trial(**r) for r in gate["panels"][i]]) for i in (0, 1)]
            reasons = sorted({reason for s in scores for reason in s.reasons})
            if level != len(references) + 1:
                reasons.append("prerequisite")
            if not reasons:
                if (
                    len(gate["retained"]) != len(references)
                    or any(a - b > 10 for a, b in zip(references, gate["retained"], strict=True))
                    or "retention" in gate["reasons"]
                ):
                    reasons.append("retention")
                else:
                    references.append(sum(s.wins for s in scores))
            if reasons != gate["reasons"]:
                raise ValueError("gate mismatch")
            gates.append(
                Gate(
                    wins=[s.wins for s in scores],
                    reasons=reasons,
                    sides=[s.sides for s in scores],
                    bounds=[s.bounds for s in scores],
                    ratios=[s.exposure if level == 6 else s.ratio for s in scores],
                )
            )
        return Study(complete=complete, arms=arms, gates=gates)
    except (OSError, ValueError, IndexError, KeyError, TypeError, OverflowError, Fault) as exc:
        raise Fault("output_mismatch", 409) from exc
