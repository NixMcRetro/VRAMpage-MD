"""Keep current app, release files and documentation on the current milestone version."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text(encoding="utf8").strip()
TAG = f"v{VERSION}"
ZIP = f"VRAMpage-MD-{TAG}-browser.zip"


class VersioningTests(unittest.TestCase):
    def test_single_canonical_version(self):
        self.assertEqual(VERSION, "0.5.3")
        self.assertTrue((ROOT / "docs/VERSIONING.md").exists())
        self.assertIn(TAG, (ROOT / "docs/VERSIONING.md").read_text())

    def test_interface_and_exports(self):
        html = (ROOT / "site/index.html").read_text()
        js = (ROOT / "site/app.js").read_text()
        self.assertIn(TAG, html)
        self.assertIn(f"modelVersion:'{VERSION}-experimental'", js)
        self.assertNotIn("v2.4", html)
        self.assertNotIn("modelVersion:'2.4-experimental'", js)

    def test_release_scripts_and_paths_agree(self):
        # v0.5.2 is already public. The fixed-version draft publisher is
        # retired, but the reviewed, read-only packaging workflow remains.
        self.assertFalse((ROOT / ".github/workflows/publish-local-release.yml").exists())
        build = (ROOT / ".github/workflows/build-website.yml").read_text()
        checks = (ROOT / ".github/workflows/source-checks.yml").read_text()
        self.assertIn('package_version="$(cat VERSION)"', build)
        self.assertIn('VRAMpage-MD-v${PACKAGE_VERSION}-browser.zip', build)
        self.assertIn('VRAMpage-MD-v${package_version}-corresponding-source.zip', build)
        self.assertIn('scripts/package-review.py', build)
        self.assertIn('scripts/package-website.py', build)
        self.assertIn('scripts/verify-corresponding-source.py', build)
        self.assertIn('--expected-sha256 "$task_source_sha"', build)
        self.assertIn('sha256sum "VRAMpage-MD-v${PACKAGE_VERSION}-browser.zip" "VRAMpage-MD-v${PACKAGE_VERSION}-corresponding-source.zip" > SHA256SUMS.txt', build)
        self.assertEqual(re.findall(r"^          name: ((?:distribution|intermediate|evidence)-.+)$", build, re.M), [
            'intermediate-verified-core-attempt-${{ github.run_attempt }}',
            'intermediate-verified-package-attempt-${{ github.run_attempt }}',
            'evidence-native-show-regression',
            'evidence-native-fx-lab-regression',
            'distribution-browser-app',
            'distribution-corresponding-source',
            'distribution-static-website',
        ])
        self.assertEqual(re.findall(r"artifact_name: ([a-z0-9-]+)\}", checks), [
            'evidence-browser-chromium-1-of-1',
            'evidence-browser-firefox-1-of-2',
            'evidence-browser-firefox-2-of-2',
            'evidence-browser-webkit-1-of-2',
            'evidence-browser-webkit-2-of-2',
        ])
        self.assertIn('name: ${{ matrix.artifact_name }}', checks)
        self.assertIn('packaged-transaction-browsers:', build)
        self.assertIn('browser: [firefox, webkit]', build)
        self.assertIn('contents: read', build)
        self.assertNotIn('contents: write', build)
        self.assertNotRegex(build, r"gh\s+release\s+(?:create|upload|edit|delete)\b")
        self.assertIn('uses: ./.github/workflows/build-website.yml', checks)
        self.assertIn("github.event_name == 'pull_request'", checks)
        self.assertIn("github.ref == 'refs/heads/main'", checks)

    def test_current_download_documentation(self):
        for path in ["README.md", "docs/README.md", "docs/RUNNING-LOCALLY.md",
                     "docs/DEPLOYMENT.md", "docs/RELEASE-HISTORY.md"]:
            content = (ROOT / path).read_text()
            self.assertIn(TAG, content, path)
            self.assertNotIn("/releases/download/v2.4.0/", content, path)

    def test_current_release_history(self):
        history = (ROOT / "docs/RELEASE-HISTORY.md").read_text()
        self.assertIn(f"**Latest stable release:** {TAG}", history)
        self.assertIn("/releases/download/v0.5.0/VRAMpage-MD-v0.5.0-browser.zip", history)
        self.assertIn(ZIP, history)
        self.assertIn("/releases/download/v0.4.1/VRAMpage-MD-v0.4.1-macos.zip", history)

    def test_historical_identifiers_remain_unchanged(self):
        # Never rewrite recorded evidence in docs/experiments/*.json.
        self.assertTrue(list((ROOT / "docs/experiments").glob("*.json")))
        self.assertIn("2.4", (ROOT / "docs/VERSIONING.md").read_text())


if __name__ == "__main__":
    unittest.main()
