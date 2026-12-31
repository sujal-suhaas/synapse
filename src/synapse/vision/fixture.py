"""Generated first-person beacon task. Family identity is fixed before frame rendering."""

from dataclasses import dataclass
from random import Random

from synapse.vision.alignment import Label, align, calibrate, partitions
from synapse.vision.capture import INTERVAL, Scope, Session


@dataclass(frozen=True)
class Example:
    session: str
    tick: int
    pixels: bytes
    label: int
    cue: float
    dim: bool
    occluded: bool


def render(x: int, y: int, dim: bool, occluded: bool) -> bytes:
    sky = 35 if dim else 70
    frame = bytearray()
    for j in range(90):
        shade = (sky + j // 2) if j < 45 else sky // 2 + (j - 45)
        frame.extend(bytes([shade]) * 160)
        if j >= 45:
            for margin in (1, 2):
                half = (j - 45) * margin
                for i in (80 - half, 80 + half):
                    if 0 <= i < 160:
                        frame[j * 160 + i] = sky + 80
    for j in range(y - 8, y + 9):
        for i in range(x - 6, x + 7):
            if occluded and i < x:
                continue
            frame[j * 160 + i] = (170 if dim else 248) if abs(i - x) + abs(j - y) < 9 else sky
    return bytes(frame)


def build() -> dict[str, list[Example]]:
    sessions = [
        (
            Scope(f"lane-{k}", f"route-{k // 2}", "fixture", labels=True),
            "train" if k < 12 else "validation" if k < 16 else "test",
        )
        for k in range(20)
    ]
    splits = partitions(sessions)
    result: dict[str, list[Example]] = {k: [] for k in ("train", "validation", "test")}
    for scope, _ in sessions:
        rng = Random(scope.session)
        flip = rng.randrange(2)
        source = object()
        clip = Session(scope)
        clip.start(source, True)
        anchors = [
            (i * 500000, i * 500100 + 3000 + (0 if i % 2 == 0 else rng.randint(-1200, 1200)))
            for i in range(9)
        ]
        fit = calibrate(anchors[::2], anchors[1::2])
        times = [k * INTERVAL for k in range(32)]
        labels = []
        context = []
        for k, t in enumerate(times):
            side = (flip + k // 4) % 2
            yaw = rng.uniform(-1, 1)
            x = 80 + (1 if side else -1) * rng.randint(19, 52) - round(5 * yaw)
            y = rng.randint(30, 55)
            dim = k % 2 == 1
            occluded = k % 4 >= 2
            clip.append(source, True, render(x, y, dim, occluded))
            # Separately assigned display command and visible geometry must agree.
            if int(x > 80) != side:
                raise ValueError("geometry label mismatch")
            labels.append(Label(round(t * 1.0002 + 3000) - 2000, side))
            context.append((yaw, dim, occluded))
        clip.stop()
        aligned = align(fit, times, labels, allowed=True)
        for k, row in enumerate(aligned):
            if row.label is None:
                raise ValueError("fixture alignment failure")
            result[splits[scope.session]].append(
                Example(scope.session, k, clip.frame(k), row.label, *context[k])
            )
    return result
