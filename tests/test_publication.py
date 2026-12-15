"""Non-publishing unit tests for the release input guard."""
import importlib.util
import io
import json
import os
import subprocess
import tarfile
import tempfile
from pathlib import Path
import stat
import sys
import unittest
import zipfile
from unittest.mock import patch
from test_website_bundle import _fixture, _put
from website_bundle import build

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location("publication", ROOT / "scripts/prepare-publication.py")
publication = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(publication)
REVIEW_SPEC = importlib.util.spec_from_file_location("review", ROOT / "scripts/package-review.py")
review = importlib.util.module_from_spec(REVIEW_SPEC)
REVIEW_SPEC.loader.exec_module(review)


def make_zip(items):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name, data in items:
            archive.writestr(name, data)
    return out.getvalue()


class PublicationTests(unittest.TestCase):
    def test_derives_exact_release_version(self):
        self.assertEqual(publication.artifact_version(make_zip([("VRAMpage-MD-v0.5.3f-browser.zip", b"x"), (publication.SUMS, b"x")])), "0.5.3f")
        self.assertEqual(publication.artifact_version(make_zip([("VRAMpage-MD-v0.5.4-browser.zip", b"x"), (publication.SUMS, b"x")])), "0.5.4")
        for name in ("VRAMpage-MD-v0.5-browser.zip", "../VRAMpage-MD-v0.5.3f-browser.zip"):
            with self.assertRaises(ValueError):
                publication.artifact_version(make_zip([(name, b"x"), (publication.SUMS, b"x")]))

    def test_exact_artifact_members(self):
        self.assertEqual(publication.exact_zip(make_zip([("one", b"1")]), ["one"]), {"one": b"1"})

    def test_extra_or_missing_members_rejected(self):
        for items in ([("one", b"1"), ("two", b"2")], [("wrong", b"1")]):
            with self.assertRaises(ValueError):
                publication.exact_zip(make_zip(items), ["one"])

    def test_symlink_rejected(self):
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as archive:
            member = zipfile.ZipInfo("one")
            member.create_system = 3
            member.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive.writestr(member, "target")
        with self.assertRaises(ValueError):
            publication.exact_zip(out.getvalue(), ["one"])

    def test_wrong_distribution_inventory_rejected(self):
        with self.assertRaisesRegex(ValueError, "inventory"):
            publication.verify_payloads({}, "a" * 40, "0.5.3f")

    def test_wrong_package_checksum_rejected_before_reading_source(self):
        files = {n: b"bad" for n in (*publication.asset_names("0.5.3f"), publication.STATIC, publication.SUMS)}
        with patch.object(publication, "verify_source_archive") as verify:
            with self.assertRaisesRegex(ValueError, "checksums"):
                publication.verify_payloads(files, "a" * 40, "0.5.3f")
            verify.assert_not_called()

    def test_untrusted_input_rejected_before_network(self):
        with patch.dict("os.environ", {"PACKAGE_RUN": "not-a-run"}):
            with patch.object(publication, "obj") as obj:
                with self.assertRaisesRegex(ValueError, "Invalid inputs"):
                    publication.main()
                obj.assert_not_called()


    def test_real_bundle_acceptance_and_tampering(self):
        self.check_bundle("0.5.3f")

    def test_stable_bundle_acceptance_and_tampering(self):
        self.check_bundle("0.5.4")

    def check_bundle(self, release_version):
        # Reuse the existing original synthetic source fixture and the real
        # corresponding-source/static packager. No production release, network,
        # commercial ROM or compiled core is used in this test.
        with tempfile.TemporaryDirectory() as temp:
            root = _fixture(Path(temp))
            beta = release_version if release_version[-1].isalpha() else None
            _put(root, "VERSION", (beta[:-1] if beta else release_version) + "\n")
            manifest_path = root / "site/cartridges.json"
            manifest = json.loads(manifest_path.read_text())
            cart = bytearray((root / "site/demo/cart.bin").read_bytes())
            cart[0] = 1
            _put(root, "site/demo/colour.bin", bytes(cart))
            colour = dict(manifest["cartridges"][0], id="colour", displayName="Colour Test",
                          path="demo/colour.bin", sha256=publication.sha(cart))
            manifest["cartridges"].append(colour)
            manifest_path.write_text(json.dumps(manifest))
            for relative in review.REQUIRED_FILES:
                if not (root / relative).exists():
                    _put(root, relative, review.NATIVE_BLITTER_MARKER if relative.endswith("vdp_render.h") else b"source fixture")
            subprocess.run(["git", "-C", str(root), "add", "."], check=True)
            subprocess.run(["git", "-C", str(root), "commit", "-qm", "release fixture"], check=True)
            commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
            dest = Path(temp) / "vrampage"
            browser_name, source_name = publication.asset_names(release_version)
            build(root, dest, beta_version=beta, published_beta=beta is not None)
            source = (dest / "source" / source_name).read_bytes()
            info = json.loads((dest / "build-info.json").read_text())
            colour_path = "demo/colour.bin"
            browser_path = Path(temp) / browser_name
            with patch.object(review, "ROOT", root), patch.object(review, "SITE", root / "site"):
                review.create_package(browser_path, beta_version=beta, website_bundle=dest)
            browser = browser_path.read_bytes()
            with zipfile.ZipFile(io.BytesIO(browser)) as archive:
                browser_members = {n: archive.read(n) for n in archive.namelist()}
                for path in dest.rglob("*"):
                    if path.is_file():
                        self.assertEqual(archive.read("VRAMpage-MD/site/" + path.relative_to(dest).as_posix()), path.read_bytes())
                self.assertEqual(archive.read("VRAMpage-MD/BUILD-INFO.json"), (dest / "build-info.json").read_bytes())
            stream = io.BytesIO()
            with tarfile.open(fileobj=stream, mode="w:gz") as archive:
                archive.add(dest, arcname="vrampage")
            files = {browser_name: browser, source_name: source,
                     publication.STATIC: stream.getvalue()}

            def checksum_bundle():
                files[publication.SUMS] = "".join(
                    f"{publication.sha(files[n])}  {n}\n"
                    for n in (browser_name, source_name)).encode()

            checksum_bundle()
            # A final package must not be accepted under a lettered name, or vice versa.
            self.assertEqual(info.get("beta_version"), beta)
            self.assertEqual(info.get("published_beta", False), beta is not None)
            publication.verify_payloads(files, commit, release_version, root, independent_core=info['core_sha256'])
            with self.assertRaisesRegex(ValueError, "Core differs"):
                publication.verify_payloads(files, commit, release_version, root, independent_core={"genplus.js": "0" * 64, "genplus.wasm": "0" * 64})
            with self.assertRaisesRegex(ValueError, "Corresponding-source identity"):
                publication.verify_payloads(files, "b" * 40, release_version, root)
            wrong_browser, wrong_source = publication.asset_names("0.6.0a")
            wrong = {wrong_browser: files[browser_name], wrong_source: files[source_name], publication.STATIC: files[publication.STATIC]}
            wrong[publication.SUMS] = "".join(f"{publication.sha(wrong[n])}  {n}\n" for n in (wrong_browser, wrong_source)).encode()
            with self.assertRaisesRegex(ValueError, "Release version"):
                publication.verify_payloads(wrong, commit, "0.6.0a", root)
            for relative in ("index.html", "source-and-licences.html", "source/" + source_name):
                key = "VRAMpage-MD/site/" + relative
                original = browser_members[key]
                browser_members[key] = original + b"tampered"
                files[browser_name] = make_zip(browser_members.items())
                checksum_bundle()
                with self.assertRaisesRegex(ValueError, "Browser index differs|Browser and static runtime differ"):
                    publication.verify_payloads(files, commit, release_version, root)
                browser_members[key] = original
            browser_members["VRAMpage-MD/site/" + colour_path] = b"tampered"
            files[browser_name] = make_zip(browser_members.items())
            checksum_bundle()
            with self.assertRaisesRegex(ValueError, "Browser payload identity"):
                publication.verify_payloads(files, commit, release_version, root)



if __name__ == "__main__":
    unittest.main()
