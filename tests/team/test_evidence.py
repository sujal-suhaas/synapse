from dataclasses import asdict
from pathlib import Path
from shutil import copyfile

import pytest

from synapse.agents.team.study import FILES, OUTPUTS, find
from synapse.agents.team.trials import ARMS, play
from synapse.api.teams import game, tag_for
from synapse.datasets.artifacts import encode, inventory


def test_incomplete_changed_and_restored(tmp_path):
    assert find(tmp_path) is None
    folder = tmp_path / "storage/simulation/teams" / ("a" * 32)
    folder.mkdir(parents=True)
    for name in FILES:
        dst = tmp_path / name
        dst.parent.mkdir(exist_ok=True, parents=True)
        copyfile(Path(name), dst)
    for name in OUTPUTS:
        (folder / name).write_bytes(b"{}")
    assert find(tmp_path) is None
    (folder / "manifest.json").write_bytes(encode(dict(files=inventory(tmp_path, FILES))))
    result = play(ARMS[1], 913000, 0)
    output = folder / "shared.json"
    data = encode(dict(matches=[asdict(result)]))
    output.write_bytes(data)
    seal = folder / "complete.json"
    seal.write_bytes(encode(inventory(folder, OUTPUTS)))
    tag = tag_for(folder)
    replay = game(tmp_path, tag, 1, 0)
    assert len(replay.frames) == result.ticks + 1 and replay.outcome == result.outcome
    for name, arm, index in [("x" * 16, 1, 0), (tag, -1, 0), (tag, 1, 100)]:
        with pytest.raises(ValueError):
            game(tmp_path, name, arm, index)
    output.write_bytes(b"{}")
    with pytest.raises(ValueError, match="artifact mismatch"):
        find(tmp_path)
    output.write_bytes(data)
    assert game(tmp_path, tag, 1, 0) == replay
    output.write_bytes(encode(dict(matches=[dict(asdict(result), digest="changed")])))
    seal.write_bytes(encode(inventory(folder, OUTPUTS)))
    with pytest.raises(ValueError, match="replay mismatch"):
        game(tmp_path, tag_for(folder), 1, 0)
    (tmp_path / FILES[0]).write_bytes(b"changed")
    with pytest.raises(ValueError, match="artifact mismatch"):
        find(tmp_path)
