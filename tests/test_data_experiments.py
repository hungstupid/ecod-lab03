import builtins
import copy
import json
from pathlib import Path
from subprocess import CompletedProcess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import numpy as np

from ecod_lab.data.benchmark import load_entry
from ecod_lab.data.datasets import (
    AI4I_FEATURES, Dataset, SOURCES, download_dataset, load_dataset, read_ai4i_csv, sha256_file,
)
from ecod_lab.data.preprocessing import make_preprocessor, preprocessing_state
from ecod_lab.data.splits import load_split, make_splits, save_splits, validate_split, split_content_sha256
from ecod_lab.evaluation.artifacts import git_state
from experiments.run_validation import code_provenance, run_one, validate_config, validate_scores


class DataPreparationTests(unittest.TestCase):
    def test_main6_reader_validates_arrays_before_deriving_feature_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp)
            path = raw / "breastw.npz"
            for X, y, error in (([1, 2, 3, 4], [0, 1, 0, 1], "feature matrix"),
                                ([[1j], [2], [3], [4]], [0, 1, 0, 1], "complex"),
                                ([[1], [2], [3], [4]], [[0, 1], [0, 1]], "binary label")):
                np.savez(path, X=X, y=y)
                spec = {"filename": path.name, "sha256": sha256_file(path), "shape": (4, 1), "anomalies": 2}
                with (patch.dict(SOURCES, {"breastw": spec}), self.subTest(error=error),
                      self.assertRaisesRegex(ValueError, error)):
                    load_dataset("breastw", raw)

    def test_ai4i_uses_only_five_operating_features_and_separate_target(self):
        header = ["UDI", "Product ID", "Type", *AI4I_FEATURES,
                  "Machine failure", "TWF", "HDF", "PWF", "OSF", "RNF"]
        content = (",".join(header) + "\n"
                   "1,L1,L,300,310,1500,40,20,1,1,1,1,1,1\n"
                   "2,H2,H,301,311,1600,41,21,0,0,0,0,0,0\n").encode()
        X, y, features = read_ai4i_csv(content)
        np.testing.assert_array_equal(X, [[300, 310, 1500, 40, 20],
                                          [301, 311, 1600, 41, 21]])
        np.testing.assert_array_equal(y, [1, 0])
        self.assertEqual(features, AI4I_FEATURES)
        self.assertEqual(X.shape[1], 5)

    def test_existing_corrupt_download_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / SOURCES["ai4i"]["filename"]
            path.write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                download_dataset("ai4i", tmp)
            self.assertEqual(path.read_bytes(), b"corrupt")

    def test_inventory_counts_missing_values_and_constants_without_fitting(self):
        dataset = Dataset("breastw", np.array([[1, np.nan], [1, 3], [1, 4]]),
                          np.array([0, 0, 1]), ("a", "b"), "fixture")
        summary = dataset.summary()
        self.assertEqual(summary["missing_per_feature"], [0, 1])
        self.assertEqual(summary["constant_feature_indices"], [0])


class BenchmarkLoaderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "extended/raw/example.npz"
        self.path.parent.mkdir(parents=True)

    def load(self, X, y):
        np.savez(self.path, X=X, y=y)
        entry = {"id": "example", "format": "npz",
                 "source": {"filename": self.path.name, "sha256": sha256_file(self.path)}}
        return load_entry(entry, self.root)

    def test_validates_label_values_and_shape_before_casting(self):
        for labels in ([0.2, 1.8], [0, np.nan], [0, np.inf], [0, -1]):
            with self.subTest(labels=labels), self.assertRaisesRegex(ValueError, "binary label"):
                self.load([[1], [2]], labels)
        with self.assertRaisesRegex(ValueError, "binary label"):
            self.load([[1], [2], [3], [4]], [[0, 1], [0, 1]])

    def test_accepts_vector_or_singleton_label_axes_with_missing_features(self):
        for labels in ([0, 1], [[0, 1]], [[0], [1]]):
            dataset, ids = self.load([[np.nan], [2]], labels)
            self.assertEqual(dataset.feature_names, ("feature_0",))
            self.assertTrue(np.isnan(dataset.X[0, 0]))
            np.testing.assert_array_equal(dataset.y, [0, 1])
            np.testing.assert_array_equal(ids, [0, 1])

    def test_rejects_empty_malformed_and_nonreal_features(self):
        for X in ([1, 2], np.empty((2, 0)), [[1], [np.inf]], [[1j], [2]]):
            with self.subTest(X=X), self.assertRaisesRegex(ValueError, "feature"):
                self.load(X, [0, 1])
        with self.assertRaisesRegex(ValueError, "unsupported format"):
            load_entry({"id": "example", "format": "misspelled"}, self.root)


class SplitTests(unittest.TestCase):
    def setUp(self):
        self.y = np.array([0] * 160 + [1] * 40)
        self.dataset = Dataset("breastw", np.arange(400).reshape(200, 2), self.y,
                               ("a", "b"), "test-fixture-source")

    def test_five_reproducible_disjoint_splits_share_one_fixed_stratified_test(self):
        first, second = make_splits(self.y), make_splits(self.y)
        for seed, split in first.items():
            validate_split(split, 200)
            self.assertEqual([len(split[k]) for k in ("train", "validation", "test")],
                             [120, 40, 40])
            np.testing.assert_array_equal(split["test"], first[0]["test"])
            for key, indices in split.items():
                np.testing.assert_array_equal(indices, second[seed][key])
                self.assertAlmostEqual(self.y[indices].mean(), 0.2)
        self.assertFalse(np.array_equal(first[0]["train"], first[1]["train"]))

    def test_odd_sample_count_uses_sklearn_rounding_and_complete_coverage(self):
        y = np.array([0] * 81 + [1] * 20)
        for split in make_splits(y).values():
            validate_split(split, 101)
            self.assertEqual([len(split[k]) for k in ("train", "validation", "test")],
                             [60, 20, 21])

    def test_overlap_and_missing_rows_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_split({"train": np.array([0, 1]), "validation": np.array([1]),
                            "test": np.array([3])}, 4)

    def test_saved_splits_round_trip_and_are_safe_to_prepare_again(self):
        with tempfile.TemporaryDirectory() as tmp:
            before = save_splits(self.dataset, tmp)
            after = save_splits(self.dataset, tmp)
            self.assertEqual(before, after)
            for seed, expected in make_splits(self.y).items():
                actual, _ = load_split(self.dataset, tmp, seed)
                for key in expected:
                    np.testing.assert_array_equal(actual[key], expected[key])

    def test_tampered_indices_rejected_even_if_manifest_hash_is_updated(self):
        with tempfile.TemporaryDirectory() as tmp:
            save_splits(self.dataset, tmp)
            directory = Path(tmp) / self.dataset.name
            path = directory / "seed_0.npz"
            split = make_splits(self.y)[0]
            split["train"][0], split["validation"][0] = (
                split["validation"][0], split["train"][0])
            np.savez_compressed(path, **split)
            manifest_path = directory / "manifest.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["files"]["0"]["sha256"] = sha256_file(path)
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "fixed stratified protocol"):
                load_split(self.dataset, tmp, 0)
            with self.assertRaisesRegex(ValueError, "existing split differs"):
                save_splits(self.dataset, tmp)

    def test_npz_header_changes_do_not_change_logical_split_fingerprint(self):
        split = make_splits(self.y)[0]
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "first.npz", Path(tmp) / "repacked.npz"
            np.savez_compressed(first, **split)
            with zipfile.ZipFile(first) as source, zipfile.ZipFile(second, "w") as target:
                for name in source.namelist():
                    header = zipfile.ZipInfo(name, date_time=(2026, 11, 14, 12, 0, 0))
                    target.writestr(header, source.read(name))
            self.assertNotEqual(sha256_file(first), sha256_file(second))
            with np.load(second, allow_pickle=False) as repacked:
                self.assertEqual(split_content_sha256(split), split_content_sha256(repacked))
                for key in split:
                    np.testing.assert_array_equal(split[key], repacked[key])


class TrainOnlyPreprocessingTests(unittest.TestCase):
    def test_median_and_scaling_learn_from_train_and_do_not_change_on_validation(self):
        train = np.array([[1, 8], [3, 8], [np.nan, 8]])
        pipeline = make_preprocessor()
        transformed = pipeline.fit_transform(train)
        before = preprocessing_state(pipeline)
        validation = pipeline.transform([[1000, 900], [np.nan, 800]])
        self.assertEqual(before, preprocessing_state(pipeline))
        self.assertEqual(before["imputer_statistics"], [2, 8])
        self.assertEqual(before["kept_feature_indices"], [0])
        self.assertEqual(before["scaler_mean"], [2])
        self.assertEqual(transformed.shape, (3, 1))
        self.assertAlmostEqual(validation[1, 0], 0)
        self.assertGreater(validation[0, 0], 100)

    def test_entirely_missing_train_column_is_not_learned_from_validation(self):
        pipeline = make_preprocessor()
        pipeline.fit_transform([[1, np.nan], [2, np.nan], [3, np.nan]])
        self.assertEqual(preprocessing_state(pipeline)["kept_feature_indices"], [0])
        self.assertEqual(pipeline.transform([[4, 999]]).shape, (1, 1))

    def test_all_constant_training_data_fails_explicitly(self):
        with self.assertRaises(ValueError):
            make_preprocessor().fit_transform(np.ones((4, 2)))


class RunnerContractTests(unittest.TestCase):
    def test_source_archive_does_not_claim_an_ancestor_git_repository(self):
        path = Path(__file__).resolve().parents[1]
        probe = CompletedProcess("git", 0, stdout=f"{path.parent}\nwrong-revision\n")
        with (patch("ecod_lab.evaluation.artifacts.shutil.which", return_value="git"),
              patch("ecod_lab.evaluation.artifacts.subprocess.run", return_value=probe),
              patch("ecod_lab.evaluation.artifacts.subprocess.check_output") as status):
            provenance = code_provenance()
            self.assertEqual(git_state(path), {"git_commit": None, "worktree_dirty": None})
        status.assert_not_called()
        self.assertIsNone(provenance["git_commit"])
        self.assertIsNone(provenance["worktree_dirty"])
        self.assertIn("experiments/run_validation.py", provenance["source_sha256"])

    def setUp(self):
        self.config = json.loads(Path("experiments/validation.json").read_text())

    def test_config_cannot_enable_test_scoring_or_change_the_five_seeds(self):
        validate_config(self.config)
        for key, value in [("protocol", "test"), ("seeds", [2026])]:
            altered = copy.deepcopy(self.config)
            altered[key] = value
            with self.assertRaises(ValueError):
                validate_config(altered)

    def test_factory_requires_explicit_score_direction(self):
        self.config["models"][0]["score_direction"] = "guess"
        with self.assertRaises(ValueError):
            validate_config(self.config)

    def test_invalid_score_shape_and_nonfinite_values_are_rejected(self):
        for scores in ([[1], [2]], [1, float("nan")], [1]):
            with self.assertRaises(ValueError):
                validate_scores(scores, 2)

    def test_unavailable_model_records_blocker_without_score_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "run"
            model_config = {"name": "pending", "factory": "ecod_lab.missing:Detector",
                            "parameters": {}, "score_direction": "higher"}
            record = run_one(model_config, np.ones((4, 2)), np.ones((2, 2)),
                             np.array([0, 1]), np.array([4, 5]), 0,
                             directory, {}, None)
            self.assertEqual(record["status"], "blocked")
            self.assertIn("dependency unavailable", record["blocked_reason"])
            self.assertEqual({p.name for p in directory.iterdir()}, {"run.json"})

    def test_real_factories_log_fitted_backend_parameters_and_separate_timings(self):
        train = np.array([[0, 0], [1, 2], [2, 1], [3, 4], [4, 3]], dtype=float)
        query = np.array([[1, 1], [100, 100]], dtype=float)
        with tempfile.TemporaryDirectory() as tmp:
            for model_config in self.config["models"]:
                name = model_config["name"]
                with self.subTest(model=name):
                    directory = Path(tmp) / name
                    record = run_one(model_config, train, query, np.array([0, 1]),
                                     np.array([5, 6]), 3, directory, {}, None)
                    self.assertEqual(record["status"], "scores_only")
                    self.assertEqual(record["model_backend"],
                                     "numpy" if name in ("ecod-paper", "hbos") else "sklearn")
                    timing = record["timings_seconds"]
                    self.assertEqual(timing["fit_plus_score"], timing["fit"] + timing["score_validation"])
                    self.assertGreaterEqual(timing["run_total"], timing["fit_plus_score"])
                    if name == "isolation-forest":
                        self.assertEqual(record["effective_parameters"]["random_state"], 3)
                        self.assertEqual(record["effective_parameters"]["max_samples_used"], 5)
                    if name == "lof":
                        self.assertEqual(record["effective_parameters"]["n_neighbors_used"], 4)
                        self.assertIs(record["effective_parameters"]["novelty"], True)
                    if name == "ecod-paper":
                        self.assertEqual(record["threshold_source"], "train")
                    with np.load(directory / "validation_scores.npz", allow_pickle=False) as arrays:
                        np.testing.assert_array_equal(arrays["X_validation"], query)
                        np.testing.assert_array_equal(arrays["row_indices"], [5, 6])

    def test_hbos_logs_numpy_after_real_optional_dependency_fallback(self):
        model_config = {"name": "hbos", "factory": "ecod_lab.models.baselines:HBOSBaseline",
                        "parameters": {"use_pyod": True}, "score_direction": "higher"}
        original_import = builtins.__import__

        def without_pyod(name, *args, **kwargs):
            if name == "pyod.models.hbos":
                raise ModuleNotFoundError("No module named 'pyod'", name="pyod")
            return original_import(name, *args, **kwargs)

        with tempfile.TemporaryDirectory() as tmp, patch("builtins.__import__", side_effect=without_pyod):
            record = run_one(model_config, np.array([[0], [1], [2], [3]]), np.array([[1], [99]]),
                             np.array([0, 1]), np.array([4, 5]), 0, Path(tmp) / "run", {}, None)
            self.assertEqual(record["status"], "scores_only")
            self.assertIs(record["requested_parameters"]["use_pyod"], True)
            self.assertEqual(record["model_backend"], "numpy")

    def test_incomplete_pyod_install_does_not_silently_use_numpy(self):
        from ecod_lab.models.baselines import HBOSBaseline

        original_import = builtins.__import__

        def broken_pyod(name, *args, **kwargs):
            if name == "pyod.models.hbos":
                raise ModuleNotFoundError("No module named 'numba'", name="numba")
            return original_import(name, *args, **kwargs)

        with (patch("builtins.__import__", side_effect=broken_pyod), self.assertRaisesRegex(ModuleNotFoundError, "numba")):
            HBOSBaseline().fit([[0], [1]])

    def test_missing_metric_dependency_keeps_real_scores_without_claiming_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "run"
            record = run_one(self.config["models"][0], np.array([[0], [1], [2]]),
                             np.array([[1], [99]]), np.array([0, 1]), np.array([3, 4]),
                             0, directory, {}, "ecod_lab.not_delivered:ranking_metrics")
            self.assertEqual(record["status"], "scores_only")
            self.assertIn("unavailable", record["metrics_blocked_reason"])
            self.assertTrue((directory / "validation_scores.npz").exists())
            self.assertFalse((directory / "metrics.json").exists())


if __name__ == "__main__":
    unittest.main()
