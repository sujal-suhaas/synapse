"""Pure gate tests. No emulated accelerator result counts as a hardware pass."""

import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from synapse.monitoring import qualification as q


def test_exact_and_near_control() -> None:
    assert q.checked_error(q.EXPECTED) == 0
    assert q.checked_error((1.0 + 1e-5,), (1.0,)) < 1.1e-5


@pytest.mark.parametrize("values", [(float("inf"),), (float("nan"),), (0.001,), ()])
def test_integrity_failure(values: tuple[float, ...]) -> None:
    with pytest.raises(ArithmeticError):
        q.checked_error(values, (0.0,))


def test_missing_framework_and_no_device() -> None:
    with patch.object(q, "import_module", side_effect=ModuleNotFoundError(name="torch")):
        code, report = q.qualify("cuda", Path.cwd())
    assert code == 2 and report["reason"] == "optional_profile_missing"
    with patch.object(q, "import_module", side_effect=OSError("PRIVATE_CANARY")):
        code, report = q.qualify("cpu", Path.cwd())
    assert code == 2 and "PRIVATE_CANARY" not in str(report)
    torch = Mock()
    torch.version.cuda = None
    with pytest.raises(q.Unavailable, match="cpu_only_build"):
        q.select_device(torch, "cuda", Path.cwd())
    torch.version.cuda = "13.4"
    torch.cuda.is_available.return_value = False
    with pytest.raises(q.Unavailable, match="cuda_unavailable"):
        q.select_device(torch, "cuda", Path.cwd())
    torch.cuda.get_device_properties.assert_not_called()


def test_explicit_cpu_does_not_initialize_gpu() -> None:
    torch = Mock()
    assert q.select_device(torch, "cpu", Path.cwd()).target == "cpu"
    torch.cuda.is_available.assert_not_called()


def test_wrong_adapter_and_pressure() -> None:
    selection = {
        "schema": 1,
        "storage": "project",
        "device": "gpu-0",
        "expected_model": "sample",
        "minimum_dedicated_bytes": 6 * 2**30,
    }
    adapter = {
        "model": "sample",
        "alias": "gpu-0",
        "dedicated_bytes": 6 * 2**30,
        "temperature_c": 45,
        "available_bytes": 4 * 2**30,
        "nvidia_index": 1,
    }
    host = {
        "schema": 1,
        "complete": True,
        "selected_device": "gpu-0",
        "adapters": [adapter],
        "volumes": {
            "project": {"available_bytes": 300_000_000_000, "total_bytes": 500_000_000_000}
        },
    }
    torch = Mock()
    torch.version.cuda = "13.4"
    torch.cuda.is_available.return_value = True
    torch.cuda.device_count.return_value = 2
    props = SimpleNamespace(name="sample", total_memory=6 * 2**30, major=8, minor=6)
    torch.cuda.get_device_properties.return_value = props
    with (
        patch.object(q, "fresh_inventory", return_value=host),
        patch.object(q, "local_selection", return_value=selection),
        patch.dict(os.environ, {}, clear=True),
    ):
        assert q.select_device(torch, "cuda", Path.cwd()).target == "cuda:1"
        props.name = "different"
        with pytest.raises(q.Unavailable, match="adapter_mismatch"):
            q.select_device(torch, "cuda", Path.cwd())
        adapter["temperature_c"] = 80
        with pytest.raises(q.Unavailable, match="gpu_temperature"):
            q.select_device(torch, "cuda", Path.cwd())
        adapter["available_bytes"] = 1
        with pytest.raises(q.Unavailable, match="gpu_memory_pressure"):
            q.select_device(torch, "cuda", Path.cwd())
        os.environ["CUDA_VISIBLE_DEVICES"] = "1"
        with pytest.raises(q.Unavailable, match="device_mapping"):
            q.select_device(torch, "cuda", Path.cwd())


def test_no_pass_on_failed_numerics() -> None:
    torch = Mock()
    torch.__version__ = "synthetic"
    torch.version.cuda = None
    with (
        patch.object(q, "load_torch", return_value=torch),
        patch.object(q, "probe", return_value=(1,)),
    ):
        code, report = q.qualify("cpu", Path.cwd())
    assert code == 1 and report["status"] == "failed" and "values" not in report
