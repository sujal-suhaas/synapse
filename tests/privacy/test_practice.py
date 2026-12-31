import pytest

from synapse.vision.capture import Scope, Session


def test_denied_and_replaced():
    src = object()
    plane = bytes(160 * 90)
    clip = Session(Scope("clip", "one", "practice"))
    with pytest.raises(PermissionError):
        clip.start(src, False)
    with pytest.raises(PermissionError):
        clip.append(src, True, plane)
    for target, focus, data, overlay in [
        (src, False, plane, False),
        (object(), True, plane, False),
        (src, True, plane + b"private message", False),
        (src, True, plane, True),
    ]:
        clip = Session(Scope("clip", "one", "practice"))
        clip.start(src, True)
        clip.append(src, True, plane)
        with pytest.raises(PermissionError):
            clip.append(target, focus, data, overlay=overlay)
        assert clip.state == "blocked"
        with pytest.raises(PermissionError):
            clip.frame(0)
        with pytest.raises(PermissionError):
            clip.start(src, True)


def test_cache_withdrawal():
    src = object()
    clip = Session(Scope("f1", "one", "fixture", labels=True))
    clip.start(src, True)
    clip.append(src, True, bytes(160 * 90))
    clip.stop()
    assert clip.cache(0, "resize", "cnn", b"sample") == b"sample"
    for pipeline, model in [("resize2", "cnn"), ("resize", "cnn2")]:
        with pytest.raises(KeyError):
            clip.cache(0, pipeline, model)
    clip.stop("withdraw")
    with pytest.raises(PermissionError):
        clip.cache(0, "resize", "cnn")
    assert clip.history == [("start", 0), ("stop", 1), ("withdraw", 1)]


def test_limits_and_no_labels():
    src = object()
    clip = Session(Scope("f1", "one", "practice"))
    clip.start(src, True)
    for _ in range(64):
        clip.append(src, True, bytes(160 * 90))
    with pytest.raises(PermissionError):
        clip.append(src, True, bytes(160 * 90))
    assert clip.state == "blocked"
    clip = Session(clip.scope)
    clip.start(src, True)
    clip.append(src, True, bytes(160 * 90))
    clip.stop()
    with pytest.raises(PermissionError):
        clip.cache(0, "v1", "model", b"data")
