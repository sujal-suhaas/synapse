"""Exercise the complete transfer with in-memory HTTP wire data. Never dial a provider."""

import hashlib
import json
from http.client import HTTPResponse
from io import BytesIO
from unittest.mock import Mock

import pytest

from scripts import download_hltv
from synapse.acquisition.adapters import hltv
from synapse.storage.catalog import Catalog

URL = "https://www.hltv.org/download/demo/42"
REFERENCE = "3" * 32
RULES = b"User-agent: *\nDisallow: /restricted\n"
BODY = b"Rar!\x1a\x07\x01\x00" + bytes(100)


def wire(data=BODY, *, status=200, headers=None):
    fields = {"Content-Length": str(len(data)), "Content-Type": "text/plain", **(headers or {})}
    head = f"HTTP/1.1 {status} reply\r\n" + "".join(f"{k}: {v}\r\n" for k, v in fields.items())
    reply = HTTPResponse(Mock(makefile=lambda *_: BytesIO((head + "\r\n").encode() + data)))
    reply.begin()
    return reply


@pytest.fixture
def network(monkeypatch):
    transport = Mock()
    transport.return_value.getresponse.side_effect = AssertionError("unexpected network")
    monkeypatch.setattr(hltv, "HTTPSConnection", transport)
    return transport


def test_offline_cli_and_missing_reference(monkeypatch, network, book):
    monkeypatch.setattr("sys.argv", ["download_hltv.py", "--url", URL])
    download_hltv.main()
    monkeypatch.setattr("sys.argv", ["download_hltv.py", "--url", URL, "--download"])
    with pytest.raises(SystemExit):
        download_hltv.main()
    with pytest.raises(hltv.Blocked):
        hltv.download(book.budget, URL, "")
    network.assert_not_called()


@pytest.mark.parametrize(
    "url",
    [
        "https://www.hltv.org/results?content=demo",
        "http://hltv.org/item.dem",
        "https://www.hltv.org.example/item.dem",
        "https://127.0.0.1/item.rar",
        "https://user@www.hltv.org/item.zip",
        "https://www.hltv.org/../a.dem",
        URL + "#fragment",
        URL + "\n",
        URL + "%2f",
    ],
)
def test_bad_url_before_request(url, network, book):
    with pytest.raises(hltv.Blocked):
        hltv.download(book.budget, url, REFERENCE)
    network.assert_not_called()


@pytest.mark.parametrize(
    "policy",
    [
        wire(b"User-agent: *\nDisallow: /download/demo*\n"),
        wire(b"User-agent: SynapseDownloader\nDisallow: /\n"),
        wire(RULES, headers={"Content-Length": "500"}),
        wire(b"<html>blocked</html>"),
        wire(status=403),
    ],
)
def test_fail_closed_robots(policy, network, book):
    network.return_value.getresponse.side_effect = [policy]
    with pytest.raises(hltv.Blocked):
        hltv.download(book.budget, URL, REFERENCE)
    assert network.return_value.request.call_count == 1
    assert network.return_value.request.call_args.args == ("GET", "/robots.txt")


@pytest.mark.parametrize(
    "magic,ext", [(BODY, "rar"), (b"PBDEMS2\0", "dem"), (b"PK\x03\x04", "zip")]
)
def test_transfer_and_redirect(book: Catalog, network, magic, ext):
    data = magic + bytes(2048)
    location = "https://demos.hltv.org/files/test.rar?private=do-not-retain"
    network.return_value.getresponse.side_effect = [
        wire(RULES),
        wire(status=302, headers={"Location": location}),
        wire(RULES),
        wire(data),
    ]
    receipt = hltv.download(book.budget, URL, REFERENCE)
    assert [c.args[1] for c in network.return_value.request.call_args_list] == [
        "/robots.txt",
        "/download/demo/42",
        "/robots.txt",
        "/files/test.rar?private=do-not-retain",
    ]
    path = book.root / "demos/packages" / receipt.package
    assert path.read_bytes() == data and path.suffix == "." + ext
    record = path.with_name("receipt.json").read_text()
    assert "do-not-retain" not in record and URL not in record
    assert json.loads(record)["sha256"] == receipt.sha256 == hashlib.sha256(data).hexdigest()
    assert receipt.size == len(data)
    with book.read() as db:
        assert db.execute("SELECT count(*) FROM holds").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM demos").fetchone()[0] == 0


@pytest.mark.parametrize(
    "reply",
    [
        wire(status=302, headers={"Location": "https://example.org/demo.rar"}),
        wire(status=403),
        wire(status=206),
        wire(headers={"Content-Length": "4000000000"}),
        wire(headers={"Content-Length": "5000"}),
        wire(headers={"Content-Encoding": "gzip"}),
        wire(b"<html>verify this browser</html>"),
    ],
)
def test_bad_responses_do_not_publish(book, network, reply):
    network.return_value.getresponse.side_effect = [wire(RULES), reply]
    with pytest.raises(hltv.Blocked):
        hltv.download(book.budget, URL, REFERENCE)
    assert network.return_value.request.call_count == 2
    assert not list((book.root / "demos/packages").glob("*"))
    with book.read() as db:
        assert db.execute("SELECT count(*) FROM holds").fetchone()[0] == 0


@pytest.mark.parametrize("error", [KeyboardInterrupt, TimeoutError])
def test_interrupt_and_retry(error, network, book):
    broken = wire()
    broken.read1 = Mock(side_effect=[BODY[:10], error])
    network.return_value.getresponse.side_effect = [wire(RULES), broken, wire(RULES), wire()]
    with pytest.raises(error):
        hltv.download(book.budget, URL, REFERENCE)
    assert not list((book.root / "demos/packages").glob("*"))
    result = hltv.download(book.budget, URL, REFERENCE)
    assert result.size == len(BODY)
