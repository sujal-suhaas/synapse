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


def test_rar_member_limit():
    from synapse.acquisition.limits import LIMITS

    assert LIMITS.member_bytes == 1536 * 1024**2

    def sample(size):
        return f"Details: RAR 5\n Name: a.dem\n Type: File\n Size: {size}\n Packed size: 800000000\n CRC32: 12345678\n Compression: RAR 5.0(v50) -m3 -md=1m\n".encode()

    assert _listing(sample(LIMITS.member_bytes))[0][0].size == LIMITS.member_bytes
    with pytest.raises(Fault, match="expansion_limit"):
        _listing(sample(LIMITS.member_bytes + 1))


def test_exact_member_selection_and_digest(book, monkeypatch):
    import zlib

    from synapse.acquisition.adapters import replays

    package = book.root / "reviewed.rar"
    package.write_bytes(b"Rar!\x1a\x07\x01\x00test")
    digest = sha256(package.read_bytes()).hexdigest()
    data = demo()
    called = []

    def pipe(folder, deadline, limit, name=None):
        if name is None:
            record = f" Type: File\n Size: {len(data)}\n Packed size: {len(data)}\n CRC32: {zlib.crc32(data):08X}\n Compression: RAR 5.0(v50) -m3 -md=1m\n"
            yield (
                "Details: RAR 5\n Name: one.dem\n" + record + " Name: two.dem\n" + record
            ).encode()
        else:
            called.append(name)
            yield data

    monkeypatch.setattr(replays, "_pipe", pipe)
    with pytest.raises(Fault, match="missing_member"):
        replays.prepare_member(book.budget, package, "missing.dem", digest)
    with pytest.raises(Fault, match="changed_input"):
        replays.prepare_member(book.budget, package, "one.dem", "0" * 64)
    assert not called
    assert (
        replays.prepare_member(book.budget, package, "two.dem", digest) == sha256(data).hexdigest()
    )
    assert called == ["two.dem"]
    with book.read() as db:
        assert db.execute("SELECT COUNT(*) FROM holds").fetchone()[0] == 0
