import copy
import hashlib
import importlib
import inspect
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))

from verify_issue11_control import verify_model_provenance


class TestIssue11ModelProvenance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = {
            "name": "ecod-paper",
            "factory": "ecod_lab.models:ECODPaper",
            "parameters": {},
            "score_direction": "higher",
        }

        module_name, attribute_name = cls.config["factory"].split(":")
        factory = getattr(
            importlib.import_module(module_name),
            attribute_name,
        )
        source = Path(inspect.getfile(factory)).resolve()

        cls.manifest = {
            "factory": cls.config["factory"],
            "source": str(source.relative_to(ROOT)),
            "snapshot_commit": "0045bfd392ee0d66c705da77e8819ccf5cd45b33",
            "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        }

        cls.original = {
            "model": copy.deepcopy(cls.config),
            "factory_source_sha256": cls.manifest["sha256"],
        }

    def verify(self, original=None, config=None, manifest=None):
        verify_model_provenance(
            original if original is not None else self.original,
            config if config is not None else self.config,
            manifest if manifest is not None else self.manifest,
            ROOT,
        )

    def test_valid_provenance_passes(self):
        self.verify()

    def test_modified_factory_metadata_fails(self):
        original = copy.deepcopy(self.original)
        original["model"]["factory"] = "missing.module:WrongModel"

        with self.assertRaises(AssertionError):
            self.verify(original=original)

    def test_missing_factory_hash_fails(self):
        original = copy.deepcopy(self.original)
        del original["factory_source_sha256"]

        with self.assertRaises(AssertionError):
            self.verify(original=original)

    def test_modified_factory_hash_fails(self):
        original = copy.deepcopy(self.original)
        original["factory_source_sha256"] = "0" * 64

        with self.assertRaises(AssertionError):
            self.verify(original=original)

    def test_modified_manifest_factory_fails(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["factory"] = "missing.module:WrongModel"

        with self.assertRaises(AssertionError):
            self.verify(manifest=manifest)

    def test_unimportable_factory_fails(self):
        config = copy.deepcopy(self.config)
        config["factory"] = "missing.module:WrongModel"

        original = {
            "model": copy.deepcopy(config),
            "factory_source_sha256": self.manifest["sha256"],
        }
        manifest = copy.deepcopy(self.manifest)
        manifest["factory"] = config["factory"]

        with self.assertRaises(AssertionError):
            self.verify(
                original=original,
                config=config,
                manifest=manifest,
            )

    def test_missing_factory_metadata_fails(self):
        original = copy.deepcopy(self.original)
        del original["model"]["factory"]

        with self.assertRaises(AssertionError):
            self.verify(original=original)

    def test_manifest_hash_mismatch_with_actual_source_fails(self):
        original = copy.deepcopy(self.original)
        manifest = copy.deepcopy(self.manifest)

        wrong_hash = "0" * 64
        original["factory_source_sha256"] = wrong_hash
        manifest["sha256"] = wrong_hash

        with self.assertRaises(AssertionError):
            self.verify(original=original, manifest=manifest)

    def test_source_hash_is_stable_across_lf_and_crlf(self):
        from verify_issue11_control import sha256_source_file

        source = b"class Example:\n    pass\n"
        crlf_source = source.replace(b"\n", b"\r\n")

        with tempfile.TemporaryDirectory() as temp_dir:
            lf_path = Path(temp_dir) / "source_lf.py"
            crlf_path = Path(temp_dir) / "source_crlf.py"

            lf_path.write_bytes(source)
            crlf_path.write_bytes(crlf_source)

            self.assertEqual(
                sha256_source_file(lf_path),
                sha256_source_file(crlf_path),
            )


if __name__ == "__main__":
    unittest.main()
