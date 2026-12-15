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
SPEC = importlib.util.spec_from_file_location("publication", ROOT / "scripts/prepare-v053e-publication.py")
publication = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(publication)


def make_zip(items):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name, data in items:
            archive.writestr(name, data)
    return out.getvalue()


class PublicationTests(unittest.TestCase):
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
            publication.verify_payloads({}, "a" * 40)

    def test_wrong_package_checksum_rejected_before_reading_source(self):
        files = {n: b"bad" for n in (publication.BROWSER, publication.SOURCE, publication.STATIC, publication.SUMS)}
        with patch.object(publication, "verify_source_archive") as verify:
            with self.assertRaisesRegex(ValueError, "checksums"):
                publication.verify_payloads(files, "a" * 40)
            verify.assert_not_called()

    def test_untrusted_input_rejected_before_network(self):
        with patch.dict("os.environ", {"SOURCE_COMMIT": "not-a-commit", "PACKAGE_RUN": "1"}):
            with patch.object(publication, "obj") as obj:
                with self.assertRaisesRegex(ValueError, "Invalid inputs"):
                    publication.main()
                obj.assert_not_called()


    def test_real_bundle_acceptance_and_tampering(self):
        # Reuse the existing original synthetic source fixture and the real
        # corresponding-source/static packager. No production release, network,
        # commercial ROM or compiled core is used in this test.
        with tempfile.TemporaryDirectory() as temp:
            root = _fixture(Path(temp))
            _put(root, "VERSION", "0.5.3\n")
            manifest_path = root / "site/cartridges.json"
            manifest = json.loads(manifest_path.read_text())
            cart = bytearray((root / "site/demo/cart.bin").read_bytes())
            cart[0] = 1
            _put(root, "site/demo/colour.bin", bytes(cart))
            colour = dict(manifest["cartridges"][0], id="colour", displayName="Colour Test",
                          path="demo/colour.bin", sha256=publication.sha(cart))
            manifest["cartridges"].append(colour)
            manifest_path.write_text(json.dumps(manifest))
            subprocess.run(["git", "-C", str(root), "add", "."], check=True)
            subprocess.run(["git", "-C", str(root), "commit", "-qm", "release fixture"], check=True)
            commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
            dest = Path(temp) / "vrampage"
            build(root, dest, beta_version=publication.BETA, published_beta=True)
            source = (dest / "source" / publication.SOURCE).read_bytes()
            info = json.loads((dest / "build-info.json").read_text())
            browser_info = json.dumps({"application": "VRAMpage MD", "application_version": "0.5.3",
                                       "source_commit": commit, "beta_version": publication.BETA,
                                       "package_format": 1}).encode()
            rom, colour_path = "demo/cart.bin", "demo/colour.bin"
            members = {n: (dest / n).read_bytes()
                       for n in (rom, colour_path, "core/genplus.js", "core/genplus.wasm")}
            browser_members = {"VRAMpage-MD/BUILD-INFO.json": browser_info,
                               "VRAMpage-MD/site/build-info.json": browser_info,
                               **{"VRAMpage-MD/site/" + n: data for n, data in members.items()}}
            browser = make_zip(browser_members.items())
            stream = io.BytesIO()
            with tarfile.open(fileobj=stream, mode="w:gz") as archive:
                archive.add(dest, arcname="vrampage")
            files = {publication.BROWSER: browser, publication.SOURCE: source,
                     publication.STATIC: stream.getvalue()}

            def checksum_bundle():
                files[publication.SUMS] = "".join(
                    f"{publication.sha(files[n])}  {n}\n"
                    for n in (publication.BROWSER, publication.SOURCE)).encode()

            checksum_bundle()
            with patch.multiple(publication, ROM=rom, COLOUR=colour_path,
                                ROM_SHA=publication.sha(members[rom]),
                                COLOUR_SHA=publication.sha(members[colour_path]),
                                CORE=info["core_sha256"]):
                # The full real SOURCE-INFO verifier and tar/ZIP checks run.
                publication.verify_payloads(files, commit)
                with self.assertRaisesRegex(ValueError, "Corresponding-source identity"):
                    publication.verify_payloads(files, "b" * 40)
                # Recalculate outer checksums to prove tampering cannot pass
                # merely by updating the transport checksum.
                browser_members["VRAMpage-MD/site/" + colour_path] = b"tampered"
                files[publication.BROWSER] = make_zip(browser_members.items())
                checksum_bundle()
                with self.assertRaisesRegex(ValueError, "Browser payload identity"):
                    publication.verify_payloads(files, commit)


if __name__ == "__main__":
    unittest.main()
