"""Non-publishing unit tests for the release input guard."""
import importlib.util
import io
from pathlib import Path
import stat
import sys
import unittest
import zipfile
from unittest.mock import patch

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


if __name__ == "__main__":
    unittest.main()
