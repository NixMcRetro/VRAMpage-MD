"""Focused tests for observational build evidence, not cache acceptance."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from component_build_evidence import file_identity, inventory, settings, upstream


class ComponentBuildEvidenceTests(unittest.TestCase):
    def test_settings_allowlist_and_absent_vs_empty(self):
        empty = settings({})
        selected = settings({"CFLAGS": "", "SECRET_TOKEN": "not evidence",
                             "PATH": "/private/path"})
        self.assertFalse(empty["CFLAGS"]["present"])
        self.assertEqual(selected["CFLAGS"], {"present": True,
            "sha256": hashlib.sha256(b"").hexdigest()})
        self.assertNotIn("SECRET_TOKEN", selected)
        self.assertNotIn("PATH", selected)
        self.assertNotEqual(empty, selected)

    def test_inventory_detects_bytes_names_modes_and_additions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            item = root / "source.c"
            item.write_bytes(b"one")
            item.chmod(0o644)
            a = inventory(root)
            self.assertEqual(a, inventory(root))
            item.write_bytes(b"two")
            b = inventory(root)
            self.assertNotEqual(a, b)
            item.chmod(0o755)
            c = inventory(root)
            self.assertNotEqual(b, c)
            item.rename(root / "other.c")
            d = inventory(root)
            self.assertNotEqual(c, d)
            item.write_bytes(b"two")
            self.assertEqual(inventory(root)["files"], 2)

    def test_inventory_rejects_empty_and_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaisesRegex(ValueError, "Empty"):
                inventory(root)
            item = root / "source.c"
            item.write_bytes(b"data")
            link = root / "link"
            link.symlink_to(item)
            with self.assertRaises(ValueError):
                file_identity(link)
            with self.assertRaises(ValueError):
                inventory(root)
            link.unlink()
            link.symlink_to(root, target_is_directory=True)
            with self.assertRaises(ValueError):
                inventory(root)

    def test_upstream_records_revision_status_without_trusting_it(self):
        for raw, expected, count in (
            (b"", True, 0),
            (b" abc path\n def nested/path\n", True, 2),
            (b"+abc path\n", False, 1),
            (b"-abc path\n", False, 1),
            (b"Uabc path\n", False, 1),
        ):
            with self.subTest(raw=raw), patch("component_build_evidence.git",
                                             side_effect=[raw, b"commit\n", b"tree\n"]):
                result = upstream(Path("/fixture"))
                self.assertEqual(result["recursive_submodule_count"], count)
                self.assertEqual(result["all_submodules_at_expected_revision"], expected)
                self.assertEqual(result["recursive_submodule_status_sha256"],
                                 hashlib.sha256(raw).hexdigest())
                self.assertEqual(result["commit"], "commit")
                self.assertEqual(result["committed_tree"], "tree")
