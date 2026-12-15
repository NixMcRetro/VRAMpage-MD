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
from website_bundle import build, label_beta_footer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location("publication", ROOT / "scripts/prepare-publication.py")
publication = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(publication)


def make_zip(items):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name, data in items:
            archive.writestr(name, data)
    return out.getvalue()


class PublicationTests(unittest.TestCase):
    def test_derives_only_lettered_version(self):
        self.assertEqual(publication.artifact_beta(make_zip([("VRAMpage-MD-v0.5.3f-browser.zip", b"x"), (publication.SUMS, b"x")])), "0.5.3f")
        for name in ("VRAMpage-MD-v0.5.3-browser.zip", "../VRAMpage-MD-v0.5.3f-browser.zip"):
            with self.assertRaises(ValueError):
                publication.artifact_beta(make_zip([(name, b"x"), (publication.SUMS, b"x")]))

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
            beta = "0.5.3f"
            browser_name, source_name = publication.asset_names(beta)
            build(root, dest, beta_version=beta, published_beta=True)
            source = (dest / "source" / source_name).read_bytes()
            info = json.loads((dest / "build-info.json").read_text())
            browser_info = json.dumps({"application": "VRAMpage MD", "application_version": "0.5.3",
                                       "source_commit": commit, "beta_version": beta,
                                       "package_format": 1}).encode()
            rom, colour_path = "demo/cart.bin", "demo/colour.bin"
            members = {n: (dest / n).read_bytes()
                       for n in (rom, colour_path, "core/genplus.js", "core/genplus.wasm", "index.html", "cartridges.json")}
            # The downloadable browser package labels the version but does not
            # insert the hosted-only source link. Exercise that real distinction.
            members["index.html"] = label_beta_footer((root / "site/index.html").read_bytes(), beta)
            self.assertNotEqual(members["index.html"], (dest / "index.html").read_bytes())
            browser_members = {"VRAMpage-MD/BUILD-INFO.json": browser_info,
                               "VRAMpage-MD/site/build-info.json": browser_info,
                               **{"VRAMpage-MD/site/" + n: data for n, data in members.items()}}
            browser = make_zip(browser_members.items())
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
            publication.verify_payloads(files, commit, beta, root, independent_core=info['core_sha256'])
            with self.assertRaisesRegex(ValueError, "Core differs"):
                publication.verify_payloads(files, commit, beta, root, independent_core={"genplus.js": "0" * 64, "genplus.wasm": "0" * 64})
            with self.assertRaisesRegex(ValueError, "Corresponding-source identity"):
                publication.verify_payloads(files, "b" * 40, beta, root)
            wrong_browser, wrong_source = publication.asset_names("0.6.0a")
            wrong = {wrong_browser: files[browser_name], wrong_source: files[source_name], publication.STATIC: files[publication.STATIC]}
            wrong[publication.SUMS] = "".join(f"{publication.sha(wrong[n])}  {n}\n" for n in (wrong_browser, wrong_source)).encode()
            with self.assertRaisesRegex(ValueError, "Lettered version"):
                publication.verify_payloads(wrong, commit, "0.6.0a", root)
            index_path = "VRAMpage-MD/site/index.html"
            for changed_index in ((dest / "index.html").read_bytes(),
                                  members["index.html"].replace(b"0.5.3f", b"0.5.3e"),
                                  members["index.html"].replace(b"</body>", b"tampered</body>")):
                browser_members[index_path] = changed_index
                files[browser_name] = make_zip(browser_members.items())
                checksum_bundle()
                with self.assertRaisesRegex(ValueError, "Browser index differs"):
                    publication.verify_payloads(files, commit, beta, root)
            browser_members[index_path] = members["index.html"]
            browser_members["VRAMpage-MD/site/" + colour_path] = b"tampered"
            files[browser_name] = make_zip(browser_members.items())
            checksum_bundle()
            with self.assertRaisesRegex(ValueError, "Browser payload identity"):
                publication.verify_payloads(files, commit, beta, root)



if __name__ == "__main__":
    unittest.main()
