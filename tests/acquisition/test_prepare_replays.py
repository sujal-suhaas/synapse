from hashlib import sha256

import pytest

from synapse.acquisition.adapters.replays import _listing, prepare
from synapse.core.jobs.domain import Fault
from tests.intake_samples import bundle, demo


def test_zip_retries_keep_original_and_existing_files(book):
    package = book.root / "source.zip"
    a, b = demo(), demo(payload=b"different")
    archive = bundle({"one/a.dem": a, "two/a.dem": b, "another.dem": a})
    package.write_bytes(archive)
    assert prepare(book.budget, package) == (2, 1)
    assert prepare(book.budget, package) == (0, 3)
    assert package.read_bytes() == archive
    assert {p.read_bytes() for p in (book.root / "demos/inbox").iterdir()} == {a, b}
    with book.read() as db:
        assert db.execute("SELECT COUNT(*) FROM demos").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM holds").fetchone()[0] == 0


def test_replay_destination_is_explicit(book):
    source = book.root / "clip.dem"
    data = demo()
    source.write_bytes(data)
    dest = book.root / "csgo/replays"
    with pytest.raises(Fault, match="expected_csgo"):
        prepare(book.budget, source, dest)
    dest.mkdir(parents=True)
    assert prepare(book.budget, source, dest) == (1, 0)
    target = dest / f"synapse-{sha256(data).hexdigest()}.dem"
    assert target.read_bytes() == data
    target.write_bytes(b"existing")
    with pytest.raises(Fault, match="name_conflict"):
        prepare(book.budget, source, dest)
    assert target.read_bytes() == b"existing"


@pytest.mark.parametrize(
    "bad",
    [
        {"../escape.dem": demo()},
        {"other.rar": b"nested"},
        {"second.dem": b"damaged"},
        {"pass.DEM": demo()},
        {"second.dem": demo(game=b"other")},
    ],
)
def test_bad_member_does_not_publish_prefix(book, bad):
    source = book.root / "batch.zip"
    source.write_bytes(bundle({"pass.dem": demo(), **bad}))
    with pytest.raises(Fault):
        prepare(book.budget, source)
    assert not list((book.root / "demos/inbox").iterdir())
    assert not list((book.root / ".runtime/diagnostics/replay-staging").iterdir())
    with book.read() as db:
        assert db.execute("SELECT COUNT(*) FROM holds").fetchone()[0] == 0


def test_rar_listing_fail_closed():
    row = b" Name: a.dem\n Type: File\n Size: 100\n Packed size: 90\n CRC32: 12345678\n Compression: RAR 5.0(v50) -m3 -md=1m\n"
    data = b"Details: RAR 5\n" + row
    assert _listing(data)[0][1] == "a.dem"
    for bad in (
        data + row,
        data.replace(b"a.dem", b"../a.dem"),
        data.replace(b"1m", b"1024m"),
        data + b" Flags: encrypted\n",
        data.replace(b"File", b"Symbolic link"),
        data.replace(b"100", b"100000"),
        data.replace(b"RAR 5", b"RAR 5, volume 1"),
    ):
        with pytest.raises(Fault):
            _listing(bad)
