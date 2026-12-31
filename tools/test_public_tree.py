import unittest

from check_public_tree import audit


class PublicTreeChecks(unittest.TestCase):
    def test_source(self):
        for name in (
            "src/module.py",
            "docs/api/v1.json",
            "configs/evaluation/inference.json",
            "README.md",
        ):
            audit(name, "100644", b"ok")

    def test_private_and_unsafe(self):
        for name in (
            "src/synapse/storage/checkpoints/weights.py",
            "checkpoints/x.json",
            "configs/private/model.json",
            "docs/../x.md",
            "src/link.dem",
            "frontend/dist/app.js",
            "docs/clip.mp4",
            "tests/x.pt",
            "src/x.npy",
            "docs/demo.zip",
        ):
            with self.assertRaises(ValueError):
                audit(name, "100644", b"x")
        for data in (
            b"header\0",
            b"ghp_" + b"a" * 40,
            b"-----BEGIN " + b"PRIVATE KEY-----",
            b"C:/" + b"Users/name/file",
        ):
            with self.assertRaises(ValueError):
                audit("README.md", "100644", data)
        with self.assertRaises(ValueError):
            audit("README.md", "120000", b"src")
