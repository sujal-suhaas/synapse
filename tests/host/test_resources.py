"""Synthetic checks. No real inventory, device, large allocations or user roots."""

import json
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from unittest.mock import patch

from src.synapse.core.profile import local_capacity, select
from src.synapse.core.resources import Profile, Refused, Request, Reservations, assess, usage

CONFIG = Path(__file__).resolve().parents[2] / "configs/hardware/laptop.json"
GB = 10**9


class ResourceTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.profile = Profile.load(CONFIG)
        self.choice = {
            "schema": 1,
            "storage": "project",
            "device": "gpu-0",
            "expected_model": "sample",
            "minimum_dedicated_bytes": 6 * GB,
        }
        self.host = {
            "schema": 1,
            "complete": True,
            "selected_device": "gpu-0",
            "adapters": [
                {"model": "sample", "alias": "gpu-0", "dedicated_bytes": 6 * GB, "nvidia_index": 1}
            ],
            "volumes": {"project": {"total_bytes": 500 * GB, "available_bytes": 300 * GB}},
        }

    def test_budget_and_alias(self) -> None:
        result = select(self.profile, self.host, self.choice)
        self.assertEqual(result.plan_bytes, 225 * GB)
        self.assertEqual(result.nvidia_index, 1)
        self.assertTrue(result.fits_full_plan)
        self.assertEqual(result.surplus_bytes, 0)
        self.assertEqual(
            select(self.profile, self.host, self.choice, existing=100).surplus_bytes, 100
        )
        for override in (
            {"device": "gpu-1"},
            {"expected_model": "other"},
            {"minimum_dedicated_bytes": 7 * GB},
            {"storage": "system"},
            {"root": "../not-allowed"},
        ):
            with self.subTest(override=override), self.assertRaises(Refused):
                select(self.profile, self.host, {**self.choice, **override})

    def test_cpu_and_missing_volume(self) -> None:
        self.host["selected_device"] = "cpu"
        cpu = {"schema": 1, "device": "cpu", "storage": "project"}
        self.assertIsNone(select(self.profile, self.host, cpu).nvidia_index)
        self.host["volumes"] = {}
        with self.assertRaises(Refused):
            select(self.profile, self.host, cpu)

    def test_quota_and_projected_headroom(self) -> None:
        request = Request("dependencies", 1 * GB, 2 * GB, GB)
        decision = assess(self.profile, request, free=83 * GB, used=GB, held={"datasets": 4 * GB})
        self.assertEqual(decision.remaining_free_bytes, 75 * GB)
        self.assertEqual(decision.category_remaining_bytes, 10 * GB)
        for free, message in ((54 * GB - 1, "floor"), (79 * GB - 1, "reserve"), (None, "unknown")):
            with self.subTest(free=free), self.assertRaisesRegex(Refused, message):
                assess(self.profile, request, free=free, used=0, held={})
        with self.assertRaisesRegex(Refused, "quota"):
            assess(
                self.profile, request, free=300 * GB, used=10 * GB, held={"dependencies": 2 * GB}
            )

    def test_invalid_values(self) -> None:
        for value in (-1, True, 1.5, None, 0, 2**63, "100"):
            with self.subTest(value=value), self.assertRaises(Refused):
                assess(self.profile, Request("demos", value), free=100 * GB, used=0, held={})
        with self.assertRaises(Refused):
            assess(self.profile, Request("invalid", 1), free=100 * GB, used=0, held={})

    def test_profile_rejects_corruption(self) -> None:
        path = self.root / "profile.json"
        data = json.loads(CONFIG.read_text(encoding="utf-8"))
        for override in (
            {"reserve_bytes": 0},
            {"floor_bytes": 1},
            {"envelope_bytes": 1},
            {"categories": {}},
            {"schema": 2},
        ):
            path.write_text(json.dumps({**data, **override}), encoding="utf-8")
            with self.assertRaises(Refused):
                Profile.load(path)

    def test_local_configuration(self) -> None:
        config = self.root / "configs/hardware/laptop.json"
        config.parent.mkdir(parents=True)
        config.write_bytes(CONFIG.read_bytes())
        with self.assertRaises(Refused):
            local_capacity(self.root, self.host)
        private = self.root / "configs/local/host.json"
        private.parent.mkdir()
        private.write_text(json.dumps(self.choice), encoding="utf-8")
        self.assertTrue(local_capacity(self.root, self.host).fits_full_plan)
        self.host["volumes"] = {"project": {"total_bytes": 300 * GB, "available_bytes": 99 * GB}}
        self.assertFalse(local_capacity(self.root, self.host).fits_full_plan)

    @patch.object(Reservations, "_free", return_value=49 * GB)
    def test_low_space_does_not_create_book(self, _free: object) -> None:
        original = self.root / "original"
        original.write_bytes(b"keep")
        with self.assertRaisesRegex(Refused, "floor"):
            Reservations(self.root, self.profile).reserve(Request("demos", 1))
        self.assertEqual(list(self.root.iterdir()), [original])
        self.assertEqual(original.read_bytes(), b"keep")

    @patch.object(Reservations, "_free", return_value=80 * GB)
    def test_concurrent_reservation_and_recovery(self, _free: object) -> None:
        barrier = Barrier(2)

        def compete(category: str) -> str:
            book = Reservations(self.root, self.profile)
            barrier.wait(timeout=5)
            try:
                return book.reserve(Request(category, 4 * GB))[0]
            except Refused as error:
                return str(error)

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(compete, ("dependencies", "datasets")))
        self.assertEqual(outcomes.count("recovery reserve"), 1, outcomes)
        token = next(item for item in outcomes if item != "recovery reserve")
        reopened = Reservations(self.root, self.profile)
        with self.assertRaisesRegex(Refused, "reserve"):
            reopened.reserve(Request("temporary", 2 * GB))
        with self.assertRaisesRegex(Refused, "unknown"):
            reopened.release("other")
        reopened.release(token)
        next_token, _ = reopened.reserve(Request("temporary", 5 * GB))
        reopened.release(next_token)
        with self.assertRaisesRegex(Refused, "unknown"):
            reopened.release(next_token)

    @patch.object(Reservations, "_free", return_value=300 * GB)
    def test_exclusive_diagnostic(self, _free: object) -> None:
        book = Reservations(self.root, self.profile)
        first, _ = book.reserve(Request("temporary", 4096), exclusive=True)
        with self.assertRaisesRegex(Refused, "already reserved"):
            book.reserve(Request("temporary", 4096), exclusive=True)
        book.release(first)
        second, _ = book.reserve(Request("temporary", 4096), exclusive=True)
        book.release(second)

    def test_existing_bytes_and_hardlinks(self) -> None:
        folder = self.root / ".venv"
        folder.mkdir()
        file = folder / "existing"
        file.write_bytes(b"abcd")
        os.link(file, folder / "duplicate")
        self.assertEqual(usage(self.root, "dependencies"), 4)
        with patch.object(Reservations, "_free", return_value=300 * GB):
            with self.assertRaisesRegex(Refused, "quota"):
                Reservations(self.root, self.profile).reserve(Request("dependencies", 15 * GB))
        self.assertEqual(file.read_bytes(), b"abcd")

    def test_rejects_path_substitution(self) -> None:
        (self.root / "demos").write_bytes(b"unexpected file")
        with self.assertRaises(Refused):
            usage(self.root, "demos")
        (self.root / "datasets").mkdir()
        with patch.object(Path, "is_junction", return_value=True):
            with self.assertRaisesRegex(Refused, "junction"):
                usage(self.root, "datasets")

    def test_no_follow_reparse_files(self) -> None:
        import stat
        from types import SimpleNamespace

        from src.synapse.core.resources import _check_path

        info = SimpleNamespace(
            st_dev=1, st_mode=stat.S_IFREG, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT
        )
        with patch.object(Path, "lstat", return_value=info), self.assertRaises(Refused):
            _check_path(self.root / "untrusted", 1)

    def test_uv_alias_must_target_exact_sibling(self) -> None:
        folder = self.root / ".runtime/install/python"
        runtime = folder / "cpython-3.12.16-windows-x86_64-none"
        alias = folder / "cpython-3.12-windows-x86_64-none"
        runtime.mkdir(parents=True)
        (runtime / "runtime").write_bytes(b"abc")
        alias.mkdir()
        with patch.object(Path, "is_junction", autospec=True, side_effect=lambda p: p == alias):
            with patch("os.readlink", return_value=str(runtime)):
                self.assertEqual(usage(self.root, "dependencies"), 3)
            with patch("os.readlink", return_value=str(self.root)):
                with self.assertRaisesRegex(Refused, "junction"):
                    usage(self.root, "dependencies")
