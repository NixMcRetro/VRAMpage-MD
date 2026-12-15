"""Exercise tracked component identity without trusting the working tree."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from component_identity import snapshot


class ComponentIdentityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Local test fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.autocrlf", "false")
        self.git("config", "core.filemode", "true")
        for name in ("scripts/build-core.sh", "scripts/build-demo-cart.py",
                     "demo-cart/build.py", "site/app.js", "site/cartridges.json",
                     ".github/workflows/source.yml", "docs/notes.md"):
            self.write(name, "original\n")
        self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args])

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "Fixture snapshot")

    def report(self, ref="HEAD"):
        return snapshot(self.root, ref, include_inventory=True)

    def changed(self, before, after):
        return {name for name in before["groups"]
                if before["groups"][name]["sha256"] != after["groups"][name]["sha256"]}

    def test_repeatable_and_worktree_independent(self):
        first = self.report()
        self.write("site/app.js", "dirty\n")
        self.write("untracked.txt", "ignored\n")
        self.assertEqual(first, self.report())
        self.assertFalse(first["reuse_eligible"])
        self.assertEqual(sum(len(v) for v in first["inventory"].values()), 9)

    def test_cartridge_change_does_not_change_core_or_frontend(self):
        before = self.report()
        self.write("demo-cart/build.py", "new ROM\n")
        self.commit()
        after = self.report()
        self.assertEqual(self.changed(before, after), {"cartridges"})
        self.assertNotEqual(before["snapshot_sha256"], after["snapshot_sha256"])
        self.assertEqual(before, self.report(before["source_commit"]))

    def test_frontend_core_and_policy_changes_are_detected(self):
        for path, groups in (
            ("site/app.js", {"frontend"}),
            ("scripts/build-core.sh", {"core"}),
            ("scripts/build-demo-cart.py", {"core", "cartridges"}),
            (".github/workflows/source.yml", {"policy"}),
            ("docs/notes.md", {"other"}),
            ("site/cartridges.json", {"cartridges", "frontend"}),
        ):
            with self.subTest(path=path):
                before = self.report()
                self.write(path, "changed\n")
                self.commit()
                self.assertEqual(self.changed(before, self.report()), groups)

    def test_mode_addition_and_deletion_change_identity(self):
        before = self.report()
        (self.root / "scripts/build-core.sh").chmod(0o755)
        self.commit()
        self.assertEqual(self.changed(before, self.report()), {"core"})
        before = self.report()
        self.write("new-root-input.txt", "unknown\n")
        self.commit()
        self.assertEqual(self.changed(before, self.report()), {"other"})
        before = self.report()
        (self.root / "demo-cart/build.py").unlink()
        self.commit()
        self.assertEqual(self.changed(before, self.report()), {"cartridges"})

    def test_rejects_symlinks_and_gitlinks(self):
        (self.root / "site/link.js").symlink_to("app.js")
        self.commit()
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            self.report()
        (self.root / "site/link.js").unlink()
        self.commit()
        oid = self.git("rev-parse", "HEAD").decode().strip()
        self.git("update-index", "--add", "--cacheinfo", "160000," + oid + ",vendor/core")
        self.git("commit", "-qm", "Gitlink")
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            self.report()
