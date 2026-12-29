"""CLI and setup tests use no native framework, downloads or private inventory."""

import json
import subprocess
import sys
from importlib.metadata import PackageNotFoundError
from pathlib import Path
from unittest.mock import patch

import pytest

from synapse.core import cli, provision
from synapse.core.resources import Profile, Refused


def test_version_help_and_fresh_interpreter() -> None:
    for flag, expected in [("--help", "doctor"), ("--version", "0.1.0.dev0"), ("doctor", '"ok"')]:
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-m", "synapse", flag],
            check=True,
            capture_output=True,
            text=True,
        )
        assert expected in result.stdout
        assert str(Path.home()) not in result.stdout


def test_no_framework_is_a_valid_control(capsys: pytest.CaptureFixture[str]) -> None:
    with patch.object(cli, "version", side_effect=PackageNotFoundError):
        assert cli.main(["doctor"]) == 0
    stdout, stderr = capsys.readouterr()
    assert "absent" in stderr
    report = json.loads(stdout)
    assert report["accelerator"] == "not_probed"
    assert report["torch_distribution"] is None
    assert report["cpu_control"] is True


def test_unsupported_architecture() -> None:
    with patch.object(cli.struct, "calcsize", return_value=4):
        assert cli.main(["doctor"]) == 2


def test_reject_invalid_command() -> None:
    with pytest.raises(SystemExit) as error:
        cli.main(["unknown"])
    assert error.value.code == 2


def test_project_environment(tmp_path: Path) -> None:
    with patch.dict("os.environ", {"UV_INDEX_URL": "private", "PYTHONPATH": "foreign"}):
        env = provision._environment(tmp_path, ".venv")
    assert "UV_INDEX_URL" not in env and "PYTHONPATH" not in env
    for key in ("TEMP", "TMP", "UV_CACHE_DIR", "UV_PROJECT_ENVIRONMENT", "UV_PYTHON_INSTALL_DIR"):
        assert Path(env[key]).is_relative_to(tmp_path)
    with pytest.raises(Refused, match="offline"):
        provision._bootstrap(env, tmp_path, offline=True)


def test_unmanaged_environment_is_preserved(tmp_path: Path) -> None:
    profile = Profile.load(Path("configs/hardware/laptop.json"))
    folder = tmp_path / ".venv"
    folder.mkdir()
    original = folder / "keep.txt"
    original.write_text("untouched", encoding="utf8")
    with patch.object(provision, "_preflight", return_value=profile):
        with pytest.raises(Refused, match="unmanaged"):
            provision.provision(tmp_path, "dev", True)
    assert original.read_text(encoding="utf8") == "untouched"


def test_verified_repeat_does_not_charge_a_second_install(tmp_path: Path) -> None:
    profile = Profile.load(Path("configs/hardware/laptop.json"))
    folder = tmp_path / ".venv-cuda"
    folder.mkdir()
    (folder / ".synapse-profile").write_text("cuda", encoding="ascii")
    with (
        patch.object(provision, "_preflight", return_value=profile),
        patch.object(provision, "local_selection", return_value={"device": "gpu-0"}),
        patch.object(provision, "_current", return_value=True),
        patch.object(provision, "_run") as run,
        patch.object(provision, "Reservations") as book,
    ):
        provision.provision(tmp_path, "cuda", True)
    book.assert_not_called()
    run.assert_called_once()
    assert run.call_args.args[0][-1] == "doctor"


def test_gpu_install_requires_gpu_selection(tmp_path: Path) -> None:
    profile = Profile.load(Path("configs/hardware/laptop.json"))
    with (
        patch.object(provision, "_preflight", return_value=profile),
        patch.object(provision, "local_selection", return_value={"device": "cpu"}),
        pytest.raises(Refused, match="NVIDIA"),
    ):
        provision.provision(tmp_path, "cuda", False)


@pytest.mark.parametrize(
    ("offline", "current", "size"),
    [
        (True, True, 128 * 1024**2),
        (True, False, 11_000_000_000),
        (False, True, 11_000_000_000),
    ],
)
def test_metadata_refresh_only_when_dependencies_verified(
    tmp_path: Path,
    offline: bool,
    current: bool,
    size: int,
) -> None:
    profile = Profile.load(Path("configs/hardware/laptop.json"))
    dest = tmp_path / ".venv-cuda"
    dest.mkdir()
    (dest / ".synapse-profile").write_text("cuda", encoding="ascii")
    with (
        patch.object(provision, "_preflight", return_value=profile),
        patch.object(provision, "local_selection", return_value={"device": "gpu-0"}),
        patch.object(provision, "_current", side_effect=[False, current]),
        patch.object(provision, "_bootstrap", return_value=("uv", "python")),
        patch.object(provision, "_run") as run,
        patch.object(provision, "Reservations") as book,
    ):
        book.return_value.reserve.return_value = ("token", None)
        provision.provision(tmp_path, "cuda", offline)
        assert book.return_value.reserve.call_args.args[0].peak == size
        sync, environment = run.call_args_list[0].args
        assert "--locked" in sync and "--inexact" not in sync
        assert ("UV_OFFLINE" in environment) is offline
