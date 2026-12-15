"""Bounded SDK evidence does not silently accept missing or unsafe inputs."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from component_sdk_state import observe, observe_path


class ComponentSDKStateTests(unittest.TestCase):
    def test_separate_payload_and_cache_mutations(self):
        with tempfile.TemporaryDirectory() as directory:
            sdk = Path(directory)
            lib = sdk / "upstream/lib"
            lib.mkdir(parents=True)
            payload = lib / "compiler.so"
            payload.write_bytes(b"library")
            cache = sdk / "upstream/emscripten/cache"
            cache.mkdir(parents=True)
            config = sdk / ".emscripten"
            config.write_text("private fixture value")
            first = observe(sdk, "fresh", {})
            self.assertFalse(first["reuse_eligible"])
            self.assertNotIn("private fixture value", str(first))
            self.assertFalse(first["evidence"]["installed_payload_subset"]["upstream/emscripten/emcc.py"]["present"])
            (cache / "generated.a").write_bytes(b"generated")
            second = observe(sdk, "fresh", {})
            self.assertEqual(first["evidence"]["installed_payload_subset"], second["evidence"]["installed_payload_subset"])
            self.assertNotEqual(first["evidence"]["cache"], second["evidence"]["cache"])
            payload.write_bytes(b"modified")
            third = observe(sdk, "fresh", {})
            self.assertNotEqual(second["evidence"]["installed_payload_subset"], third["evidence"]["installed_payload_subset"])
            config.write_text("changed configuration")
            fourth = observe(sdk, "runtime-configured", {})
            self.assertNotEqual(third["evidence"]["configuration"], fourth["evidence"]["configuration"])
            self.assertNotIn("installed_payload_subset", fourth["evidence"])

    def test_internal_link_identity_and_external_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sdk = root / "sdk"
            sdk.mkdir()
            (sdk / "one").write_bytes(b"1")
            (sdk / "two").write_bytes(b"2")
            link = sdk / "link"
            link.symlink_to("one")
            first = observe_path(sdk, link, [0, 0])
            link.unlink()
            link.symlink_to("two")
            self.assertNotEqual(first, observe_path(sdk, link, [0, 0]))
            link.unlink()
            outside = root / "outside"
            outside.write_bytes(b"external")
            link.symlink_to(outside)
            with self.assertRaisesRegex(ValueError, "escaped"):
                observe_path(sdk, link, [0, 0])
            with self.assertRaises(ValueError):
                observe(sdk, "fresh", {"EM_CACHE": str(outside)})
            link.unlink()
            link.symlink_to("missing")
            with self.assertRaises(FileNotFoundError):
                observe_path(sdk, link, [0, 0])

    def test_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            sdk = Path(directory)
            item = sdk / "file"
            item.write_bytes(b"abc")
            with patch("component_sdk_state.MAX_BYTES", 2):
                with self.assertRaisesRegex(ValueError, "byte budget"):
                    observe_path(sdk, item, [0, 0])
            with patch("component_sdk_state.MAX_ENTRIES", 1):
                with self.assertRaisesRegex(ValueError, "entry budget"):
                    observe_path(sdk, item, [1, 0])
