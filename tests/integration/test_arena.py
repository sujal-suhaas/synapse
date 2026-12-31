from synapse.api.arena import project
from synapse.selfplay.league import NAMES, schedule
from synapse.selfplay.population import digest
from synapse.selfplay.records import decide, publish
from tests.api.test_service import service


def fixture(folder):
    folder.mkdir(parents=True)
    data = dict(
        reasons=[],
        pins={},
        retention={"G1": [49, 49], "G2": [48, 47]},
        cycles=[],
        training=[dict(draws={"older": 128}, steps={"older": 5600}, mass=[0, 30, 0, 0])] * 3,
        stats=[dict(name=n, rating=1500, entropy=1.0, lanes=2, captures=1) for n in NAMES],
        matrix=[
            dict(a=a, b=b, wins=40, draws=0, losses=60, low=0.33, high=0.47, left=0.4, right=0.4)
            for a, b, _ in schedule()[::100]
        ],
    )
    for name in ("G0", "G1", "G2", "games", "manifest"):
        item = {"name": name, "private": "internal only"}
        publish(folder / f"{name}.json", item)
        data["pins"][name] = digest(item)
    publish(folder / "report.json", data)
    return data


def test_rollback_and_corruption(tmp_path, monkeypatch):
    from synapse.core.resources import Reservations

    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    folder = tmp_path / "storage" / "simulation" / "league" / ("a" * 32)
    with service(tmp_path) as client:
        client.pair()
        assert client.call("/arena") == dict(studies=[], incomplete=0)
        record = fixture(folder)
        binding = digest(record)
        assert client.call("/arena")["incomplete"] == 1
        assert decide(folder, binding) == "promote"
        tag = project(folder, record).tag
        response = client.call("/arena")
        assert "internal only" not in str(response)
        assert response["studies"][0]["decisions"] == ["promote"]
        assert decide(folder, binding, rollback=True) == "rollback"
        assert client.call("/arena")["studies"][0]["decisions"] == ["promote", "rollback"]
        client.call(f"/arena/{tag}/1000", expected=422)
        client.call(f"/arena/{tag}/0", expected=409)
        (folder / "G2.json").write_bytes(b"corrupt")
        assert client.call("/arena") == dict(studies=[], incomplete=1)
