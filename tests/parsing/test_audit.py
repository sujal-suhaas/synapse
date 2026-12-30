from io import BytesIO

import pytest

from synapse.acquisition.header import read_header
from synapse.core.jobs.domain import Fault
from synapse.parsing.adapters.probe import fixture
from synapse.parsing.audit import Agreement, Clock, Event, Sample, Trace, compare


def test_generated_envelope():
    data = fixture()
    assert data == fixture() and len(data) == 78
    header = read_header(BytesIO(data), len(data))
    assert (header.map_name, header.build, header.protocol) == ("de_grid", 10001, 14000)
    for invalid in (b"x" + data[1:], data[:-1], data[:20]):
        with pytest.raises(Fault):
            read_header(BytesIO(invalid), len(invalid))


def test_independent_clock_reference():
    clock = Clock(((7, 0), (8, 333334), (10, 1000000)), 1)
    assert clock.error_us == 1
    assert clock.at(9) == 666667
    with pytest.raises(ValueError, match="outside"):
        clock.at(11)
    for middle in ((7, 2), (9, 0), (8, 500000), (8, -1)):
        with pytest.raises(ValueError):
            Clock(((7, 0), middle, (10, 1000000)), 1)
    with pytest.raises(ValueError):
        Clock(((0, 0), (64, 1000000)), 0)


def test_position_identity_clock_and_same_tick_event_disagreement():
    clock = Clock(((1, 0), (2, 50), (3, 100)), 0)
    other = Clock(((1, 0), (2, 51), (3, 102)), 0)
    start = Sample(1, "a", 1, "left", 1, (0.0, 0.0, 0.0))
    end = Sample(3, "a", 2, "right", 2, None)
    fire = Event(2, 0, 1, "fire", "a")
    hit = Event(2, 1, 1, "hit", "a")
    first = Trace(clock, (start, end), (fire, hit))
    second = Trace(
        other,
        (
            start._replace(xyz=(3.0, 4.0, 0.0)),
            end._replace(round_id=1, life=1),
            end._replace(actor="b"),
        ),
        (hit._replace(ordinal=0), fire._replace(ordinal=1), Event(3, 0, 2, "start", None)),
    )
    assert compare(first, second) == Agreement(2, 1, 1, 1, 1, 5.0, 2, 2, 1, 2)
    assert compare(first, first) == Agreement(2, 0, 0, 0, 1, 0.0, 0, 2, 0, 0)
    unrelated = Trace(clock, (end._replace(actor="b"),), ())
    assert compare(first, unrelated) == Agreement(0, 3, 0, 0, 0, None, None, 0, 2, 0)
    for samples in (
        (),
        (end, start),
        (start, start),
        (start._replace(xyz=(1.0, 2.0, float("nan"))),),
    ):
        with pytest.raises(ValueError):
            Trace(clock, samples, ())
    for events in ((hit, fire), (fire, fire)):
        with pytest.raises(ValueError):
            Trace(clock, (start,), events)
