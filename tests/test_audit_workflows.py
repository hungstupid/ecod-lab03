import csv
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from sklearn.model_selection import train_test_split

from ecod_lab.data.benchmark import array_hash
from ecod_lab.data.datasets import Dataset, sha256_file, sha256_source_file
from ecod_lab.data.splits import validate_split
from ecod_lab.evaluation.metrics import ranking_metrics
from experiments import audit_data, audit_mechanisms, audit_scores, week4_pca
from experiments.run_validation import code_provenance, write_json
from experiments.verify_reproduction_scores import verify as verify_replay


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, rows[0])
        writer.writeheader()
        writer.writerows(rows)


class WeekFourArtifactTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.output = self.root / "scores"
        self.plan = week4_pca.load_plan()
        self.partition = self.plan["partition"]
        self.env = audit_scores.read_json(week4_pca.ROOT / "experiments/week2-lock.json")["environment"]
        ids = np.arange(48, dtype=np.int64)
        X = np.column_stack((ids.astype(float), ((ids * 37) % 29).astype(float)))
        self.labels = ids % 2
        train, evaluation = train_test_split(ids, test_size=0.2, random_state=2026, stratify=self.labels)
        self.evaluation = np.sort(evaluation)
        self.path = self.root / "sample.npz"
        np.savez(self.path, X=X, y=self.labels)
        entry = {"id": "sample", "file": self.path.name, "sha256": sha256_file(self.path),
                 "shape": list(X.shape), "positives": int(self.labels.sum()),
                 "split_sha256": array_hash(np.sort(train), self.evaluation),
                 "content_sha256": array_hash(X, self.labels, ids)}
        self.plan["datasets"] = [entry, {**entry, "id": "alternative"}]

    def generate(self):
        with (patch("experiments.week4_pca.load_plan", return_value=self.plan),
              patch("experiments.week4_pca.environment", return_value=self.env), redirect_stdout(StringIO())):
            week4_pca.run(self.root, self.output, False, current_source=True)

    def verify(self):
        with patch("experiments.audit_scores.load_plan", return_value=self.plan):
            return audit_scores.verify_week4(self.output, self.root, replay=True)

    def refresh_manifest(self):
        paths = sorted(path for path in self.output.iterdir() if path.name != "SHA256SUMS")
        (self.output / "SHA256SUMS").write_text(
            "".join(f"{sha256_file(path)}  {path.name}\n" for path in paths), encoding="utf-8"
        )

    def test_load_split_rejects_wrong_hash_and_wrong_split(self):
        entry = self.plan["datasets"][0]
        with self.assertRaisesRegex(ValueError, "source checksum"):
            week4_pca.load_split({**entry, "sha256": "0" * 64}, self.partition, self.root, False)
        with self.assertRaisesRegex(ValueError, "split differs"):
            week4_pca.load_split({**entry, "split_sha256": "0" * 64}, self.partition, self.root, False)
        _, _, _, evaluation = week4_pca.load_split(entry, self.partition, self.root, False)
        np.testing.assert_array_equal(evaluation, self.evaluation)

    def test_frozen_plan_and_invalid_runtime_fail_before_loading_data(self):
        bad = self.root / "edited-plan.json"
        write_json(bad, self.plan)
        with patch("experiments.week4_pca.PLAN", bad), self.assertRaisesRegex(ValueError, "frozen contents"):
            week4_pca.run(self.root, self.output, False)
        with (patch("experiments.week4_pca.environment", return_value={"packages": {}}),
              self.assertRaisesRegex(ValueError, "requirements-week2")):
            week4_pca.run(self.root, self.output, False, current_source=True)
        self.assertFalse(self.output.exists())

    def test_frozen_model_mismatch_cannot_be_labeled_historical(self):
        with (patch("experiments.week4_pca.environment", return_value=self.env),
              patch("experiments.week4_pca.frozen_sources", return_value={"experiments/week4_pca.py": "1" * 64}),
              patch("experiments.week4_pca.load_split") as load,
              self.assertRaisesRegex(ValueError, "Frozen Week 4 source differs")):
            week4_pca.run(self.root, self.output, False)
        load.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_output_cannot_overwrite_or_trigger_download(self):
        self.generate()
        original = sha256_file(self.output / "summary.csv")
        with patch("experiments.week4_pca.load_split") as load, self.assertRaises(FileExistsError):
            week4_pca.run(self.root, self.output, True, current_source=True)
        load.assert_not_called()
        self.assertEqual(sha256_file(self.output / "summary.csv"), original)

    def test_success_requires_both_positive_gains_and_minimum_mean(self):
        for values, expected in (([0.01, 0.01], True), ([0.03, 0], False), ([0.006, 0.009], False),
                                 ([-0.02, 0.15], False)):
            with self.subTest(values=values):
                result = week4_pca.confirmation(dict(zip(("first", "second"), values)), 0.01)
                self.assertIs(result["passes"], expected)

    def test_verifier_rejects_changed_file_and_rewritten_source_metadata(self):
        self.generate()
        self.verify()
        path = self.output / "provenance.json"
        meta = audit_scores.read_json(path)
        meta["source_hashes_lf"]["experiments/week4_pca.py"] = "0" * 64
        write_json(path, meta)
        with self.assertRaisesRegex(ValueError, "checksum differs"):
            self.verify()
        self.refresh_manifest()
        with self.assertRaisesRegex(ValueError, "replay source hashes differ"):
            self.verify()

    def test_rehashed_pca_scores_still_have_to_match_branches_and_row_ids(self):
        self.generate()
        path = self.output / "sample-scores.csv"
        rows = audit_scores.read_rows(path)
        rows[0]["pca"] = float(rows[0]["pca"]) + 0.01
        write_rows(path, rows)
        self.refresh_manifest()
        with self.assertRaises(AssertionError):
            self.verify()
        rows[0]["row_id"] = rows[1]["row_id"]
        write_rows(path, rows)
        self.refresh_manifest()
        with self.assertRaises(AssertionError):
            self.verify()

    def test_rehashed_week4_state_still_has_to_match_training_data(self):
        self.generate()
        path = self.output / "provenance.json"
        for field, replacement, error in (
            ("pca_rank", 1, ValueError),
            ("pca_scales", [2.0, 2.0], AssertionError),
            ("pca_components", [[1.0, 0.0], [0.0, 1.0]], AssertionError),
            ("pca_group_counts", {"A": 1, "N": 1}, ValueError),
        ):
            with self.subTest(field=field):
                original = audit_scores.read_json(path)
                changed = {**original["datasets"]["sample"], field: replacement}
                write_json(path, {**original, "datasets": {**original["datasets"], "sample": changed}})
                self.refresh_manifest()
                with self.assertRaises(error):
                    self.verify()
                write_json(path, original)

    def test_rehashed_metrics_and_false_confirmation_are_rejected(self):
        self.generate()
        meta_path, summary = self.output / "provenance.json", self.output / "summary.csv"
        rows = audit_scores.read_rows(summary)
        old_ap = rows[0]["ap"]
        rows[0]["ap"] = 0.123456789
        write_rows(summary, rows)
        self.refresh_manifest()
        with self.assertRaises(AssertionError):
            self.verify()
        rows[0]["ap"] = old_ap
        write_rows(summary, rows)
        meta = audit_scores.read_json(meta_path)
        meta["confirmation"]["passes"] = not meta["confirmation"]["passes"]
        write_json(meta_path, meta)
        self.refresh_manifest()
        with self.assertRaisesRegex(ValueError, "decision differs"):
            self.verify()


class AuditScoringTests(unittest.TestCase):
    def test_rank_metrics_handle_ties_and_direction(self):
        labels, scores = np.array([1, 0, 1, 0]), np.array([2., 2., 1., 0.])
        result = audit_scores.ranked_metrics(labels, scores)
        self.assertAlmostEqual(result["ap"], (0.5 + 2 / 3) / 2)
        self.assertEqual(result["roc_auc"], 0.625)
        self.assertEqual(result, ranking_metrics(labels, scores))
        self.assertAlmostEqual(audit_scores.ranked_metrics(labels, -scores)["roc_auc"], 0.375)
        for y, s in ((np.zeros(4), scores), (labels, scores.astype(complex)), (labels, np.full(4, np.nan))):
            with self.subTest(y=y, scores=s), self.assertRaises(ValueError):
                audit_scores.ranked_metrics(y, s)

    def test_missing_duplicate_and_extra_rows_are_rejected(self):
        correct = [{"seed": 0}, {"seed": 1}]
        for rows in (correct[:1], [correct[0], correct[0]], [*correct, {"seed": 2}]):
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, "duplicate"):
                audit_scores.index_rows(rows, lambda row: row["seed"], {0, 1})

    def test_historical_verifier_rejects_rehashed_run_and_duplicate_ids(self):
        cfg = {"datasets": [{"id": "sample"}], "seeds": [0], "models": [{"name": "ecod-paper"}]}
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            relative = Path("sample/seed_0/ecod-paper/run.json")
            run = root / relative
            run.parent.mkdir(parents=True)
            score_path = run.with_name("validation_scores.npz")
            np.savez(score_path, row_indices=[1, 1], y_true=[0, 1], scores=[0, 1], raw_scores=[0, 1])
            meta = {"dataset": "sample", "seed": 0, "model": cfg["models"][0], "status": "complete",
                    "split": "validation", "test_scored": False, "score_convention": "higher_is_more_anomalous",
                    "scores_sha256": sha256_file(score_path)}
            write_rows(root / "per_run.csv", [{"dataset": "sample", "model": "ecod-paper", "seed": 0,
                                                "status": "complete", "error": ""}])
            write_json(run, meta)
            records = [{"path": relative.as_posix(), "sha256": sha256_file(run)}]
            with self.assertRaisesRegex(ValueError, "duplicate rows"):
                audit_scores.verify_suite(root, cfg, "validation", records)
            write_json(run, {**meta, "score_convention": "lower"})
            with self.assertRaisesRegex(ValueError, "provenance differs"):
                audit_scores.verify_suite(root, cfg, "validation", records)

    def test_reproduction_verifier_rejects_duplicates_and_nonfinite_metrics(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {"protocol": "equivalent_to_paper_table4_pool_only", "test_scored": False,
                        "models": [{"name": "ecod-paper"}], "pool_sizes": {"sample": 12}, "args": {"trials": "1"}}
            write_json(root / "run.json", manifest)
            row = {"dataset": "sample", "trial": 0, "model": "ecod-paper", "status": "ok", "error": "",
                   "backend": "numpy", "roc_auc": "1.0", "n_eval": 2, "n_anomaly_eval": 1}
            raw = root / "scores/sample/trial_0/ecod-paper.npz"
            raw.parent.mkdir(parents=True)
            np.savez(raw, row_indices=[1, 4], y_true=[0, 1], scores=[0, 1])
            trials = root / "trials.csv"
            write_rows(trials, [row])
            self.assertEqual(verify_replay(root), (1, 0.0))
            write_rows(trials, [row, row])
            with self.assertRaisesRegex(ValueError, "duplicate"):
                verify_replay(root)
            write_rows(trials, [{**row, "roc_auc": "nan"}])
            with self.assertRaisesRegex(ValueError, "Invalid Table IV AUC"):
                verify_replay(root)


class AuditDataAndMechanismsTests(unittest.TestCase):
    def test_exact_keys_and_overlap_of_rows_with_distinct_ids(self):
        X = np.array([[-0., np.nan], [0., np.nan], [2., 3.], [4., 5.]])
        keys = audit_data.row_keys(X)
        self.assertEqual(keys[0], keys[1])
        _, groups = np.unique(keys, return_inverse=True)
        split = {"train": np.array([0, 2]), "validation": np.array([1]), "test": np.array([3])}
        y = np.array([0, 1, 0, 1])
        data = Dataset("sample", X, y, ("a", "b"), "fixture")
        row = audit_data.fold_row("main6", {"id": "sample"}, data, np.arange(4), groups, split, 0)
        self.assertEqual(row["train_validation_shared_vectors"], 1)
        self.assertEqual(row["train_test_shared_vectors"], 0)
        with self.assertRaisesRegex(ValueError, "overlapping source row IDs"):
            audit_data.fold_row("main6", {"id": "sample"}, data, np.array([5, 5, 7, 8]), groups, split, 0)

    def test_group_split_respects_all_three_partitions_and_all_rows(self):
        X = np.repeat(np.arange(40, dtype=float), 2).reshape(-1, 1)
        y = np.tile([0, 1], 40)
        first = audit_mechanisms.group_holdout_split(X, y, 0)
        validate_split(first, len(y))
        for left, right in combinations(first.values(), 2):
            self.assertFalse(np.intersect1d(X[left], X[right]).size)
        second = audit_mechanisms.group_holdout_split(X, y, 1)
        np.testing.assert_array_equal(first["test"], second["test"])
        train, val = audit_mechanisms.group_partition(X, y, first, seed=0)
        self.assertFalse(np.intersect1d(np.r_[train, val], first["test"]).size)
        self.assertFalse(np.intersect1d(X[train], X[val]).size)
        with self.assertRaisesRegex(ValueError, "disjoint"):
            audit_mechanisms.group_partition(X, y, {**first, "validation": first["train"]}, seed=0)

    def test_audit_provenance_includes_runner_data_model_and_metric_sources(self):
        source = code_provenance("experiments/audit_mechanisms.py")["source_sha256"]
        for path in ("experiments/audit_mechanisms.py", "src/ecod_lab/data/preprocessing.py",
                     "src/ecod_lab/models/ecod_background_pca.py", "src/ecod_lab/evaluation/metrics.py"):
            self.assertEqual(sha256_source_file(audit_mechanisms.week2.ROOT / path), source[path])


if __name__ == "__main__":
    unittest.main()
