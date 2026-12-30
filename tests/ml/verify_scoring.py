"""Run the complete blind protocol with generated rows and temporary local state."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock

from synapse.datasets.artifacts import encode
from synapse.evaluation.cohort import match, np
from synapse.evaluation.controls import NAMES
from synapse.evaluation.sealed import evaluate, freeze
from synapse.imitation.trainer import Batches, train
from synapse.models.movement import COUNTS
from synapse.monitoring.qualification import Device
from synapse.storage.checkpoints import Journal

ROOT = Path(__file__).resolve().parents[2]


def recording(*, sealed=False):
    ticks = np.arange(65)
    raw = np.zeros((65, 18))
    raw[:, 1] = 62500 * ticks
    raw[:, 2] = ticks
    raw[:, 5] = 16
    raw[:, 7] = 16
    raw[:, 8] = 1
    rows = {"observations": raw, "anchors": raw[31:, :2], "rounds": np.array([[0, 300]])}
    if not sealed:
        rows["labels"] = targets(raw)
    return match("g0", rows, {"scale": {"mean": [0] * 6, "scale": [1] * 6}})


def targets(raw):
    return np.column_stack((raw[31:-8, :2], raw[39:, 2:4] - raw[31:-8, 2:4]))


class Protocol(unittest.TestCase):
    def test_freeze_before_join(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            path = Path(folder)
            pilot = Mock()
            pilot.book.root = ROOT
            pilot.basis = {"split": "fixture"}
            pilot.load.side_effect = lambda name: [recording(sealed=True)]

            def attach(data):
                return data.attach(targets(data.raw))

            pilot.join_test.side_effect = attach
            log = Journal(path, lambda: None, create=True)
            try:
                watch = Mock(pilot=pilot, device=Device("cpu"), samples=[])
                cfg = json.loads((ROOT / "configs/training/movement.json").read_bytes())
                cfg.update(epochs=1, seeds=[17], batch=8)
                log.save("experiment", encode({"binding": {"config": cfg}}))
                log.save(
                    "controls",
                    encode(
                        {
                            "validation": {
                                m: {"cost": {"seconds": 1}, "metrics": {"mean": i, "count": 26}}
                                for i, m in enumerate(NAMES)
                            }
                        }
                    ),
                )
                weights = io.BytesIO()
                np.savez(weights, weights=np.zeros((513, 2)))
                log.save("coefficients", weights.getvalue())
                data = recording()
                batch = Batches([data], "cpu", train=True)
                for name in COUNTS:
                    for resume in [False, True]:
                        log.attempt = str(resume)
                        done = train(
                            log,
                            watch,
                            batch,
                            data,
                            batch,
                            name,
                            17,
                            resume=resume,
                            pause_after=None if resume else 1,
                            save_at=None,
                        )
                        self.assertEqual(done, resume)
                with self.assertRaises(ValueError):
                    evaluate(log, watch)
                freeze(log, watch)
                pilot.join_test.assert_not_called()
                # The fixture's test latch must live in the temporary checkout.
                pilot.book.root = path
                evaluate(log, watch)
                report = log.record("report")
                self.assertEqual(report["eligible"], 26)
                self.assertEqual(report["metrics"]["velocity"]["mean"], 0)
                with self.assertRaises(ValueError):
                    evaluate(log, watch)
                pilot.join_test.assert_called_once()
            finally:
                log.db.close()


if __name__ == "__main__":
    unittest.main()
