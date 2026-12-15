"""Observe real input mutations and reject unsafe or incomplete evidence."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from component_compile_inputs import compare_pinned, configured_inputs, inventory, tree_entries


class ComponentCompileInputsTests(unittest.TestCase):
    def test_pinned_checkout_content_and_untracked_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args):
                return subprocess.check_output(["git", "-C", str(root), *args])
            git("init", "-q")
            git("config", "user.name", "Test Fixture")
            git("config", "user.email", "fixture@example.invalid")
            item = root / "source.c"
            item.write_text("original\n")
            git("add", "source.c")
            git("commit", "-qm", "Pinned fixture")
            first = tree_entries(root, checkout=True)
            self.assertEqual(len(first), 1)
            self.assertTrue(compare_pinned(root, root, first)["matches_pinned_tree"])
            item.write_text("patched\n")
            second = tree_entries(root, checkout=True)
            self.assertNotEqual(inventory(first), inventory(second))
            self.assertFalse(compare_pinned(root, root, second)["matches_pinned_tree"])
            item.write_text("original\n")
            (root / "unexpected.h").write_text("new")
            self.assertEqual(compare_pinned(root, root, tree_entries(root, checkout=True))["mismatch_count"], 1)

    def test_inventory_rejects_symlink_and_empty_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(ValueError):
                tree_entries(root)
            (root / "source.c").write_text("original")
            (root / "link").symlink_to(root / "source.c")
            with self.assertRaises(ValueError):
                tree_entries(root)

    def test_configuration_changes_and_missing_link_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "CMakeFiles" / "core.dir"
            target.mkdir(parents=True)
            cache = root / "CMakeCache.txt"
            cache.write_text("CMAKE_C_COMPILER:FILEPATH=/sdk/clang\nCMAKE_GENERATOR:INTERNAL=Unix Makefiles\nCMAKE_C_FLAGS:STRING=-O2\nSECRET:STRING=not logged\n")
            flags = target / "flags.make"
            flags.write_text("C_FLAGS = -O2\n")
            link = target / "link.txt"
            link.write_text("clang core.o\n")
            first = configured_inputs(root)
            self.assertNotIn("SECRET", first["selected_cache_entries"])
            self.assertNotIn("-O2", str(first))
            flags.write_text("C_FLAGS = -O3\n")
            self.assertNotEqual(first, configured_inputs(root))
            link.unlink()
            with self.assertRaisesRegex(ValueError, "Missing generated"):
                configured_inputs(root)

    def test_generated_compiler_record_when_not_cached(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "CMakeFiles" / "core.dir"
            target.mkdir(parents=True)
            version = root / "CMakeFiles" / "3.31.6"
            version.mkdir()
            (root / "CMakeCache.txt").write_text(
                "CMAKE_GENERATOR:INTERNAL=Unix Makefiles\n")
            (target / "flags.make").write_text("C_FLAGS = -Oz\n")
            (target / "link.txt").write_text("emcc core.o\n")
            record = version / "CMakeCCompiler.cmake"
            record.write_text('set(CMAKE_C_COMPILER "/sdk/emcc")\n')
            first = configured_inputs(root)
            self.assertIn("CMakeFiles/3.31.6/CMakeCCompiler.cmake", first["generated"])
            record.write_text('set(CMAKE_C_COMPILER "/other/emcc")\n')
            self.assertNotEqual(first, configured_inputs(root))
            record.write_text('set(CMAKE_C_COMPILER "")\n')
            with self.assertRaisesRegex(ValueError, "Missing CMake compiler"):
                configured_inputs(root)
            record.unlink()
            with self.assertRaisesRegex(ValueError, "Missing CMake compiler"):
                configured_inputs(root)
