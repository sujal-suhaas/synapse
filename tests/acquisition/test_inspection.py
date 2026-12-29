import os
import stat
import struct
import sys
import zipfile
from dataclasses import replace
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import pytest

from synapse.acquisition.header import Header, read_header
from synapse.acquisition.inspection import inspect_selection, location, transfer
from synapse.acquisition.limits import LIMITS
from synapse.acquisition.selection import Picker, opened, scan
from synapse.core.jobs.domain import Fault, digest, uid
from synapse.core.resources import usage
from tests.intake_samples import bundle, demo, field


@pytest.fixture
def inbox(tmp_path: Path) -> Path:
    folder = tmp_path / "demos" / "inbox"
    folder.mkdir(parents=True)
    return folder


def inspect(inbox: Path, **kwargs: int):
    root = inbox.parents[1]
    return inspect_selection(
        root, [entry.identity for entry in scan(root)[0]], replace(LIMITS, **kwargs)
    )


def test_envelope_only_no_identity_exposure() -> None:
    for name, expected in [(b"de_mirage", "de_mirage"), (b"", ""), (b"private-server-canary", "")]:
        data = demo(name)
        assert read_header(BytesIO(data), len(data)) == Header(expected or None, 14000, None)


@pytest.mark.parametrize(
    ("data", "code"),
    [
        (b"HL2DEMO\0" + bytes(46), "invalid_signature"),
        (demo()[:-2], "invalid_footer"),
        (demo(stamp=b"HL2DEMO\0"), "invalid_stamp"),
        (demo(game=b"other"), "unsupported_game"),
        (demo(extra=field(5, b"de_other")), "invalid_header"),
        (demo()[:16] + bytes([65]) + demo()[17:], "unsupported_header"),
        (demo()[:17] + b"\xff" * 12, "invalid_varint"),
        (demo()[:19], "truncated_demo"),
    ],
)
def test_reject_bad_header(data: bytes, code: str) -> None:
    with pytest.raises(Fault, match=code):
        read_header(BytesIO(data), len(data))


def test_picker_scope_ttl_overlap_and_file_replacement(inbox: Path) -> None:
    root = inbox.parents[1]
    folder = inbox / "set"
    folder.mkdir()
    target = folder / "one.dem"
    target.write_bytes(demo())
    (folder / "two.dem").write_bytes(demo())
    picker = Picker(root)
    view = picker.choices("session")
    handles = [item["handle"] for item in view["choices"]]
    assert len(handles) == 3 and str(inbox) not in str(view)
    with pytest.raises(Fault, match="selection_expired"):
        picker.choose("someone_else", view["listing"], handles)
    with pytest.raises(Fault, match="invalid_selection"):
        picker.choose("session", view["listing"], ["../two.dem"])
    assert len(picker.choose("session", view["listing"], handles)) == 2
    with (
        patch("synapse.acquisition.selection.monotonic", return_value=1e20),
        pytest.raises(Fault, match="expired"),
    ):
        picker.choose("session", view["listing"], handles)
    original = scan(root)[0][0]
    target.rename(folder / "original.dem")
    target.write_bytes(demo())
    with pytest.raises(Fault, match="source_changed"):
        picker.choose("session", view["listing"], handles)
    with pytest.raises(Fault, match="source_changed"), opened(root, original):
        pass


def test_count_depth_hard_link_and_scan_cancellation(inbox: Path) -> None:
    root = inbox.parents[1]
    target = inbox / "one.dem"
    target.write_bytes(demo())
    os.link(target, inbox / "two.dem")
    nested = inbox / "a"
    nested.mkdir()
    (nested / "one.dem").write_bytes(demo())
    visible, flags = scan(root, replace(LIMITS, depth=0))
    assert not visible and flags == {"linked_input": 2, "depth_limit": 1}
    with pytest.raises(Fault, match="scan_limit"):
        scan(root, replace(LIMITS, directory_entries=1))
    with pytest.raises(Fault, match="cancelled"):
        scan(root, cancel=lambda: True)


def test_link_does_not_admit_a_target_or_block_a_peer(inbox: Path) -> None:
    root = inbox.parents[1]
    valid = inbox / "ok.dem"
    valid.write_bytes(demo())
    junction = inbox / "excluded"
    junction.mkdir()
    (junction / "outside.dem").write_bytes(demo())
    with patch.object(Path, "is_junction", autospec=True, side_effect=lambda p: p == junction):
        selected, flags = scan(root)
        assert flags == {"linked_input": 1} and len(selected) == 1
        assert usage(root, "demos") == len(demo())
        assert inspect_selection(root, [selected[0].identity])[0].sha256 == digest(demo())


@pytest.mark.parametrize(
    "name",
    [
        "../a.dem",
        "/a.dem",
        r"C:\a.dem",
        "x.dem:stream",
        "x/../../a.dem",
        "NUL.dem",
        "x . /a.dem",
        "c:/a.dem",
        "COM1.dem",
        r"\\net\share\x.dem",
        "a//b.dem",
        "a/./b.dem",
    ],
)
def test_unsafe_archive_path_isolated(inbox: Path, name: str) -> None:
    (inbox / "cases.zip").write_bytes(bundle({name: b"bad", "good.dem": demo()}))
    bad, good = inspect(inbox, chunk=7)
    assert bad.reason == "unsafe_name" and good.sha256 == digest(demo())
    assert list(inbox.iterdir()) == [inbox / "cases.zip"]


def test_zip_conflicts_links_nested_and_reserved_size(inbox: Path) -> None:
    link = zipfile.ZipInfo("link.dem")
    link.create_system = 3
    link.external_attr = (stat.S_IFLNK | 0o777) << 16
    data = bundle(
        {
            "Ok/": b"",
            "Ok/1.dem": demo(),
            "ok/1.DEM": demo(),
            link: b"target",
            "inside.zip": bytes(20),
            "large.dem": bytes(40000),
            "valid.dem": demo(),
        }
    )
    (inbox / "test.zip").write_bytes(data)
    assert [c.reason for c in inspect(inbox)] == [
        "name_conflict",
        "name_conflict",
        "linked_input",
        "nested_archive",
        "expansion_limit",
        None,
    ]
    assert inspect(inbox, members=1)[0].reason == "archive_limit"
    assert inspect(inbox, central_bytes=16)[0].reason == "archive_limit"
    assert inspect(inbox, member_bytes=32)[-1].reason == "member_size"
    with pytest.raises(Fault, match="batch_limit"):
        inspect(inbox, batch_bytes=1)


def test_zip_corruption_encryption_and_false_length(inbox: Path) -> None:
    target = inbox / "bad.zip"
    data = bytearray(bundle({"x.dem": demo(), "y.dem": demo()}))
    central = data.index(b"PK\x01\x02")
    data[6] |= 1
    data[central + 8] |= 1
    target.write_bytes(data)
    assert [c.reason for c in inspect(inbox)] == ["encrypted_member", None]
    data[6] &= 254
    data[central + 8] &= 254
    for pos in (22, central + 24):
        struct.pack_into("<I", data, pos, 4)
    target.write_bytes(data)
    assert [c.reason for c in inspect(inbox)] == ["expansion_limit", None]
    data[-18] = 1
    target.write_bytes(data)
    assert inspect(inbox)[0].reason == "multi_volume"
    data = bytearray(bundle({"x.dem": demo()}, zipfile.ZIP_STORED))
    data[data.index(b"generated")] ^= 1
    target.write_bytes(data)
    assert inspect(inbox)[0].reason == "damaged_member"
    target.write_bytes(data[:-16])
    assert inspect(inbox)[0].reason == "invalid_zip"


def test_verified_copy_duplicate_and_hash_race(inbox: Path) -> None:
    root = inbox.parents[1]
    raw = demo(payload=bytes(range(251)) * 43)
    item = inbox / "sample.zip"
    original = bundle({"a.dem": raw})
    item.write_bytes(original)
    candidate = inspect(inbox, chunk=33)[0]
    attempt = uid()
    seen = []
    transfer(root, candidate, attempt, None, seen.append, replace(LIMITS, chunk=37))
    assert seen[0] == 0 and seen[-1] == len(raw)
    assert location(root, attempt).read_bytes() == raw
    transfer(root, candidate, uid(), attempt, seen.append)
    assert len(list((root / "demos/vault").iterdir())) == 1
    with pytest.raises(Fault, match="source_changed"):
        transfer(root, replace(candidate, sha256="0" * 64), uid(), None, seen.append)
    location(root, attempt).write_bytes(raw[:-1] + b"x")
    with pytest.raises(Fault, match="existing_copy_damaged"):
        transfer(root, candidate, uid(), attempt, seen.append)
    assert item.read_bytes() == original


def test_denied_and_unavailable_inputs(inbox: Path) -> None:
    target = inbox / "demo.dem"
    target.write_bytes(demo())
    (inbox / "private.rar").write_bytes(demo())
    assert [c.reason for c in inspect(inbox)] == [None, "adapter_disabled"]
    with patch.object(Path, "open", side_effect=PermissionError):
        assert inspect(inbox)[0].reason == "input_locked"


@pytest.mark.skipif(sys.platform != "win32", reason="Windows exclusive open")
def test_os_file_lock(inbox: Path) -> None:
    import ctypes
    from ctypes import wintypes

    target = inbox / "locked.dem"
    target.write_bytes(demo())
    win = ctypes.WinDLL("kernel32", use_last_error=True)
    create = win.CreateFileW
    create.restype = wintypes.HANDLE
    handle = create(str(target), 0x80000000, 0, None, 3, 0, None)
    assert handle not in (None, ctypes.c_void_p(-1).value)
    try:
        assert inspect(inbox)[0].reason == "input_locked"
    finally:
        win.CloseHandle(wintypes.HANDLE(handle))
    assert inspect(inbox)[0].reason is None
