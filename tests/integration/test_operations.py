"""Only isolated local projections, synthetic counters and public plan fields."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from synapse.api.operations import Hardware, Project, Storage
from synapse.core.jobs.domain import segment, uid
from synapse.core.resources import Profile, Refused, Request, Reservations
from synapse.monitoring import live, project, sensors, space
from synapse.storage.catalog import Catalog


@pytest.fixture
def book(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Catalog:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    data = Catalog(tmp_path, Profile.load(Path("configs/hardware/laptop.json")))
    data.initialize()
    return data


def test_first_counter_zero_reset_and_missing(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    counts = iter([100, 100, 90])
    times = iter([1.0, 2.0, 3.0])
    monkeypatch.setattr(sensors, "monotonic", lambda: next(times))
    provider = sensors.Sensors(tmp_path)
    provider.ps = SimpleNamespace(
        Error=OSError,
        cpu_percent=lambda _: 0,
        virtual_memory=lambda: SimpleNamespace(total=1000, available=500),
        sensors_battery=lambda: None,
        disk_io_counters=lambda **_: SimpleNamespace(read_bytes=next(counts), write_bytes=100),
    )
    first = provider.sample()
    assert first["cpu_percent"] is None and first["missing"]["cpu_percent"] == "first_sample"
    assert first["missing"]["gpu_percent"] == "selection_missing"
    second = provider.sample()
    assert second["cpu_percent"] == second["read_bytes_s"] == second["write_bytes_s"] == 0
    assert second["plugged"] is None and second["gpu_power_w"] is None
    assert "plugged" in second["missing"] and "cpu_percent" not in second["missing"]
    third = provider.sample()
    assert third["read_bytes_s"] is None and third["missing"]["read_bytes_s"] == "counter_reset"
    assert set(third["missing"]) == {k for k in sensors.FIELDS if third[k] is None}
    assert all(sensors.finite(v) is None for v in (True, -1, float("inf"), float("nan"), 2**64))
    provider.close()


def test_gpu_selection_and_per_sensor_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    local = tmp_path / "configs/local"
    local.mkdir(parents=True)
    choice = local / "host.json"
    choice.write_text(
        json.dumps({"schema": 1, "device": "cpu", "storage": "project"}), encoding="utf8"
    )
    assert sensors.Graphics(tmp_path).issue == "cpu_selected"
    choice.write_text(
        json.dumps(
            {
                "schema": 1,
                "device": "gpu-2",
                "storage": "project",
                "expected_model": "test device",
                "minimum_dedicated_bytes": 100,
            }
        ),
        encoding="utf8",
    )
    stopped = []

    class Unsupported(Exception):
        pass

    def unavailable(*args):
        raise Unsupported("private provider text")

    driver = SimpleNamespace(
        nvmlInit=lambda: None,
        nvmlShutdown=lambda: stopped.append(True),
        NVMLError=Unsupported,
        nvmlDeviceGetCount=lambda: 2,
        nvmlDeviceGetHandleByIndex=lambda i: i,
        nvmlDeviceGetName=lambda _: "test device",
        nvmlDeviceGetMemoryInfo=lambda _: SimpleNamespace(used=75, total=100, free=25),
        nvmlDeviceGetUtilizationRates=lambda _: SimpleNamespace(gpu=0),
        nvmlDeviceGetTemperature=unavailable,
        nvmlDeviceGetPowerUsage=unavailable,
        nvmlClocksEventReasonSwThermalSlowdown=1,
        nvmlClocksEventReasonHwThermalSlowdown=2,
        nvmlClocksEventReasonHwPowerBrakeSlowdown=4,
        NVML_TEMPERATURE_GPU=2,
        nvmlDeviceGetCurrentClocksEventReasons=lambda _: 1,
    )
    monkeypatch.setattr(sensors, "import_module", lambda _: driver)
    assert sensors.Graphics(tmp_path).issue == "device_mismatch"
    assert stopped == [True]
    driver.nvmlDeviceGetName = lambda i: "test device" if i == 0 else "other"
    adapter = sensors.Graphics(tmp_path)
    try:
        assert adapter.alias == "gpu-2" and adapter.handle == 0
        sample = adapter.sample()
        assert sample["vram_used_bytes"] == 75 and sample["gpu_percent"] == 0
        assert sample["gpu_temperature_c"] is None and sample["gpu_power_w"] is None
        assert sample["thermal_throttle"] and not sample["power_brake"]
        assert "private" not in str(sample)
    finally:
        adapter.close()
    assert len(stopped) == 2


def test_replay_window_and_staleness(book: Catalog, monkeypatch: pytest.MonkeyPatch) -> None:
    stream = live.Stream(book, book.root)
    empty = Hardware.model_validate(stream.snapshot(0, 300))
    assert empty.stale and empty.age_s is None and not empty.items
    frame = {
        **dict.fromkeys(sensors.FIELDS),
        "missing": dict.fromkeys(sensors.FIELDS, "sensor_unavailable"),
    }
    frame["cpu_percent"] = 0
    del frame["missing"]["cpu_percent"]
    stream.record(frame, None, 1)
    seen = stream.snapshot(0, 1)["last_valid_at"]["cpu_percent"]
    for _ in range(305):
        stream.record(
            {
                **frame,
                "cpu_percent": None,
                "missing": dict.fromkeys(sensors.FIELDS, "sensor_unavailable"),
            },
            None,
            1,
        )
    gap = Hardware.model_validate(stream.snapshot(1, 300))
    assert (
        gap.reset and len(gap.items) == 300 and gap.sequence == 306 and gap.items[0].sequence == 7
    )
    assert gap.last_valid_at["cpu_percent"] == seen
    assert stream.snapshot(306, 2)["items"] == []
    assert stream.snapshot(304, 2)["reset"] is False
    assert stream.snapshot(303, 2)["reset"] is True
    assert stream.snapshot(999, 5)["reset"] is True
    monkeypatch.setattr(live, "monotonic", lambda: stream.last_tick + 6)
    assert stream.snapshot(0, 2)["stale"] is True


def test_dispatch_requires_a_fresh_memory_reading(
    book: Catalog, monkeypatch: pytest.MonkeyPatch
) -> None:
    stream = live.Stream(book, book.root)
    clock = 100.0
    monkeypatch.setattr(live, "monotonic", lambda: clock)
    frame = {**dict.fromkeys(sensors.FIELDS), "missing": {}}
    stream.record(frame, None, 5)
    assert stream.dispatch_hold() == "monitor_unavailable"
    frame["ram_available_bytes"] = book.profile.ram_headroom
    stream.record(frame, None, 5)
    clock += 15
    assert stream.dispatch_hold() is None
    clock += 0.01
    assert stream.dispatch_hold() == "monitor_unavailable"
    page = Hardware.model_validate(stream.snapshot(0, 300))
    assert page.stale and page.dispatch_hold == stream.dispatch_hold()
    stream.record(frame, None, 5)
    assert stream.dispatch_hold() is None


def test_holds_are_live_and_scans_are_bounded(
    book: Catalog, monkeypatch: pytest.MonkeyPatch
) -> None:
    monitor = space.Inventory(book, book.root)
    monitor.scan()
    before = Storage.model_validate(monitor.snapshot())
    assert before.held_bytes == 0 and len(before.categories) == 7 and before.free_bytes is not None
    token, _ = book.budget.reserve(Request("temporary", 1024, 2048))
    try:
        view = Storage.model_validate(monitor.snapshot())
        assert view.held_bytes == 3072 and view.projected_free_bytes == view.free_bytes - 3072
        assert view.measured_at == before.measured_at and not view.stale
        assert "holds.sqlite" not in view.model_dump_json() and token not in view.model_dump_json()
    finally:
        book.budget.release(token)
    monkeypatch.setattr(space, "MAX_ENTRIES", 0)
    monitor.scan()
    assert all(
        c["used_bytes"] is None and c["issue"] == "scan_limit"
        for c in monitor.snapshot()["categories"]
    )
    monkeypatch.setattr(monitor, "reservations", lambda: None)
    assert monitor.snapshot()["projected_free_bytes"] is None
    monitor.close()


def test_unreadable_volume_and_changing_categories(
    book: Catalog, monkeypatch: pytest.MonkeyPatch
) -> None:
    monitor = space.Inventory(book, book.root)

    def fail(*args, **kwargs):
        raise Refused("private name")

    monkeypatch.setattr(space, "usage", fail)
    monkeypatch.setattr(space.shutil, "disk_usage", fail)
    monitor.scan()
    data = Storage.model_validate(monitor.snapshot())
    assert data.free_bytes is None and data.projected_free_bytes is None
    assert all(c.used_bytes is None for c in data.categories)
    assert "private name" not in data.model_dump_json()
    monitor.close()


def test_public_projection_rejects_local_prose(tmp_path: Path) -> None:
    absent = Project.model_validate(project.projection(tmp_path))
    assert absent.revisions == [] and absent.source == "unavailable" and absent.tasks == []
    original = Path(project.PLAN).read_text(encoding="utf8")
    (tmp_path / project.PLAN).write_text(original + "\nPrivate test note\n", encoding="utf8")
    (tmp_path / project.LEDGER).write_text(
        "| K01 · Private test note |\n| K99 · Unknown |\n", encoding="utf8"
    )
    result = Project.model_validate(project.projection(tmp_path))
    assert len(result.tasks) == len(project.TASKS) and result.issues == ["K01"]
    assert not result.ledger_complete and "Private test note" not in result.model_dump_json()
    assert (
        project.tasks(original.replace("Initialize continuity", "<script>private</script>")) == []
    )
    assert project.tasks(original.replace("**Status** COMPLETED", "**Status** UNKNOWN", 1)) == []
    for state in ("READY", "PAUSED"):
        changed = original.replace("**Status** COMPLETED", f"**Status** {state}", 1)
        assert project.tasks(changed)[0]["status"] == state
    assert (
        project.tasks(
            original.replace(
                "**Status** COMPLETED", "**Status** COMPLETED\n- **Status** COMPLETED", 1
            )
        )
        == []
    )


def test_checked_in_labels_agree_with_plan() -> None:
    result = Project.model_validate(project.projection(Path.cwd()))
    assert len(result.tasks) == 63 and result.ledger_complete
    assert "P2-M02-T002" in {item.id for item in result.tasks}


def test_worker_waits_then_releases_slot_at_pressure_boundary(book: Catalog) -> None:
    stream = live.Stream(book, book.root)

    def meter(**values: object) -> None:
        stream.record(
            {
                **dict.fromkeys(sensors.FIELDS),
                "missing": {},
                "ram_available_bytes": book.profile.ram_headroom,
                **values,
            },
            None,
            1,
        )

    identity = book.command(uid(), "create", preset="quick")["job_id"]
    assert stream.dispatch_hold() == "monitor_starting"
    meter(thermal_throttle=True)
    assert book.claim(hold=stream.dispatch_hold()) is None
    assert book.job(identity)["blocked"] == "thermal_throttle"
    with book.read() as db:
        assert db.execute("SELECT count(*) FROM holds").fetchone()[0] == 0
    cursor = book.snapshot()["event_cursor"]
    meter(thermal_throttle=None)
    assert book.claim(hold=stream.dispatch_hold()) is None
    assert book.snapshot()["event_cursor"] == cursor
    meter(thermal_throttle=False)
    assert stream.dispatch_hold() is None
    work = book.claim(hold=stream.dispatch_hold())
    assert work and book.started(work) == "RUNNING"
    meter(ram_available_bytes=book.profile.ram_headroom - 1)
    assert stream.dispatch_hold() is None
    meter(ram_available_bytes=book.profile.ram_headroom - 1)
    assert stream.dispatch_hold() == "system_memory"
    assert book.progress(work, 1, segment(0), hold=stream.dispatch_hold()) == "PAUSING"
    book.finish(work, outcome="boundary")
    saved = book.job(identity)
    assert saved["state"] == "PAUSED" and saved["fault"] == "system_memory"
    assert saved["progress"]["completed"] == 1
    with book.read() as db:
        assert db.execute("SELECT count(*) FROM holds").fetchone()[0] == 0
    meter(ram_available_bytes=book.profile.ram_headroom)
    assert stream.dispatch_hold() is None
    assert book.claim(hold=stream.dispatch_hold()) is None
    book.command(uid(), "resume", job=identity, revision=saved["revision"])
    new = book.claim(hold=stream.dispatch_hold())
    assert new and new.completed == 1
    meter(power_brake=True)
    assert book.started(new, hold=stream.dispatch_hold()) == "PAUSING"
    book.finish(new, outcome="boundary")
    assert book.job(identity)["fault"] == "power_brake"
    meter(power_brake=False)
    assert stream.dispatch_hold() is None


def test_stop_wins_a_simultaneous_pressure_pause(book: Catalog) -> None:
    identity = book.command(uid(), "create", preset="quick")["job_id"]
    work = book.claim()
    assert work and book.started(work) == "RUNNING"
    book.command(uid(), "stop", job=identity, revision=book.job(identity)["revision"])
    assert book.progress(work, 1, segment(0), hold="thermal_throttle") == "STOPPING"
    book.finish(work, outcome="boundary")
    assert book.job(identity)["state"] == "STOPPED"
