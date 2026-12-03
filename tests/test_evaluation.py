from contextlib import redirect_stdout
from io import StringIO
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from ecod_lab.evaluation import ranking_metrics
from ecod_lab.evaluation.artifacts import DATASETS, MODELS, load_runs, write_run
from ecod_lab.evaluation.report import aggregate, generate_report, select_examples
from ecod_lab.evaluation.artifacts import file_sha256
from ecod_lab.evaluation.explanations import explain_ecod
from ecod_lab.models import ECODPaper
from experiments import demo_evaluation


def metadata(**changes):
    return {"schema_version": 1, "is_demo": False, "dataset": "breastw", "model": "ecod",
            "dataset_source": "unit-test fixture", "seed": 0, "split": "validation",
            "protocol": "fixed_train", "split_id": "fixture-split", "score_direction": "higher",
            "source_commit": "fixture-commit", "backend": "numpy", "params": {},
            "preprocessing": "none", "hardware": "test", "versions": {"numpy": np.__version__},
            "fit_seconds": 1.0, "score_seconds": 0.5,
            "threshold": 0.5, "threshold_source": "train", **changes}


class RankingMetricsTest(unittest.TestCase):
    def test_hand_computed(self):
        # Sorted labels: 1,0,1,0 => AP=(1+2/3)/2; 3 of 4 positive-negative pairs.
        result = ranking_metrics([0, 1, 0, 1], [0.1, 0.4, 0.6, 0.9])
        self.assertAlmostEqual(result["ap"], 5 / 6)
        self.assertAlmostEqual(result["roc_auc"], 3 / 4)

    def test_ties(self):
        self.assertEqual(ranking_metrics([0, 0, 0, 1], [2, 2, 2, 2]), {"ap": 0.25, "roc_auc": 0.5})

    def test_explicit_direction_no_auto_flip(self):
        self.assertEqual(ranking_metrics([0, 1], [2, 1])["roc_auc"], 0)
        self.assertEqual(ranking_metrics([0, 1], [2, 1], score_direction="lower")["roc_auc"], 1)

    def test_invalid_inputs(self):
        for labels, scores in [([], []), ([0, 0], [1, 2]), ([1, 1], [1, 2]),
                               ([0, 2], [1, 2]), ([0, 1], [1, np.nan]),
                               ([0, 1], [1, np.inf]), ([0, 1], [1]), ([[0, 1]], [[1, 2]])]:
            with self.subTest(labels=labels, scores=scores), self.assertRaises(ValueError):
                ranking_metrics(labels, scores)

    def test_complex_inputs_cannot_be_coerced_into_scores_or_labels(self):
        with self.assertRaisesRegex(ValueError, "real"):
            ranking_metrics([0, 1], np.array([0, 2 + 1j]))
        with self.assertRaisesRegex(ValueError, "binary|both 0"):
            ranking_metrics(np.array([0, 1], dtype=complex), [0.1, 0.2])


class ArtifactReportingTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def write(self, directory="raw/0", **changes):
        write_run(self.root / directory, metadata(**changes), ["a", "b", "c", "d"],
                  [1, 1, 0, 1], [0.9, 0.8, 0.7, 0.1], features={"x__value": [9, 8, 7, 1]})

    def test_demo_records_source_hash_without_a_git_checkout(self):
        output = self.root / "demo"
        with (patch("experiments.demo_evaluation.git_state",
                    return_value={"git_commit": None, "worktree_dirty": None}),
              redirect_stdout(StringIO())):
            demo_evaluation.main(["--output", str(output)])
        runs = load_runs(output)
        self.assertEqual(len(runs), 20)
        expected = f"sha256:{file_sha256(demo_evaluation.__file__)}"
        self.assertTrue(all(run["meta"]["source_commit"] == expected for run in runs))

    def test_sample_sd_and_single_run(self):
        self.write()
        rows = load_runs(self.root / "raw")
        self.assertIsNone(aggregate(rows)[0]["ap_std"])
        self.write("raw/1", seed=1, fit_seconds=3)
        summary = aggregate(load_runs(self.root / "raw"))[0]
        self.assertEqual(summary["n_runs"], 2)
        self.assertEqual(summary["fit_seconds_mean"], 2)
        self.assertAlmostEqual(summary["fit_seconds_std"], np.sqrt(2))

    def test_examples_include_two_tp_one_fp_one_fn(self):
        self.write()
        examples, _ = select_examples(load_runs(self.root / "raw")[0])
        self.assertEqual([e["category"] for e in examples], ["TP", "TP", "FP", "FN"])
        self.assertEqual(examples[0]["row_id"], "a")
        self.assertEqual(examples[0]["features"], {"value": "9"})

    def test_reject_test_and_validation_threshold(self):
        for changes in ({"split": "test"}, {"threshold_source": "validation"}, {"fit_seconds": -1}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.write(**changes)

    def test_duplicate_run_and_incomplete_coverage(self):
        self.write()
        with self.assertRaises(ValueError):
            load_runs(self.root / "raw", require_complete=True)
        self.write("raw/duplicate")
        with self.assertRaisesRegex(ValueError, "Duplicate run"):
            load_runs(self.root / "raw")

    def test_mismatched_rows_and_backend_are_rejected(self):
        self.write()
        self.write("raw/other", model="lof", split_id="different")
        with self.assertRaisesRegex(ValueError, "share row IDs"):
            load_runs(self.root / "raw")

    def test_different_backend_across_seeds_not_averaged(self):
        self.write()
        self.write("raw/other", seed=1, backend="pyod")
        with self.assertRaisesRegex(ValueError, "Do not pool"):
            load_runs(self.root / "raw")

    def test_no_demo_real_mix(self):
        self.write()
        self.write("raw/other", seed=1, is_demo=True)
        with self.assertRaisesRegex(ValueError, "mix demo"):
            load_runs(self.root / "raw")

    def test_complete_120_run_contract(self):
        for dataset in DATASETS:
            for model in MODELS:
                for seed in range(5):
                    self.write(f"raw/{dataset}/{model}/{seed}", dataset=dataset, model=model, seed=seed)
        self.assertEqual(len(load_runs(self.root / "raw", require_complete=True)), 120)

    def test_report_recomputes_and_records_provenance(self):
        self.write()
        summary = generate_report(self.root / "raw", self.root / "report", make_plots=False)
        text = (self.root / "report/summary.md").read_text(encoding="utf-8")
        self.assertIn("VALIDATION RESULTS", text)
        self.assertIn(f"{summary[0]['ap_mean']:.4f}", text)
        provenance = json.loads((self.root / "report/provenance.json").read_text())
        self.assertEqual(len(provenance["input_sha256"]), 2)
        self.assertTrue((self.root / "report/summary.tex").is_file())
        with self.assertRaises(FileExistsError):
            generate_report(self.root / "raw", self.root / "report", make_plots=False)

    def write_hung(self, status="complete"):
        directory = self.root / "hung/ecod/0"
        directory.mkdir(parents=True)
        score_path = directory / "validation_scores.npz"
        np.savez_compressed(score_path, row_indices=[4, 7, 9, 11], y_true=[1, 1, 0, 1],
                            scores=[0.9, 0.8, 0.7, 0.1], raw_scores=[0.9, 0.8, 0.7, 0.1])
        record = {"schema_version": 1, "dataset": "breastw", "seed": 0,
                  "protocol": "fixed_train_validation_only", "test_scored": False,
                  "status": status, "model": {"name": "ecod-paper", "score_direction": "higher"},
                  "source_sha256": "source-hash", "split_sha256": "split-hash", "n_validation": 4,
                  "code": {"git_commit": "fixture", "worktree_dirty": False},
                  "environment": {"python": "test", "platform": "test", "thread_environment": {}},
                  "timings_seconds": {"fit": 1, "score_validation": 0.5}, "effective_parameters": {},
                  "preprocessing": {"kept_feature_indices": [0]}, "model_backend": "numpy",
                  "scores_sha256": file_sha256(score_path)}
        path = directory / "run.json"
        path.write_text(json.dumps(record), encoding="utf-8")
        if status == "complete":
            path.with_name("metrics.json").write_text(
                json.dumps(ranking_metrics([1, 1, 0, 1], [0.9, 0.8, 0.7, 0.1])), encoding="utf-8")
        return path

    def test_hung_npz_contract_and_checksum(self):
        path = self.write_hung()
        run = load_runs(self.root / "hung")[0]
        self.assertEqual(run["meta"]["model"], "ecod")
        self.assertEqual(run["rows"][0]["row_id"], "4")
        self.assertEqual(run["metrics"], ranking_metrics([1, 1, 0, 1], [0.9, 0.8, 0.7, 0.1]))
        with path.with_name("validation_scores.npz").open("ab") as stream:
            stream.write(b"tampered")
        with self.assertRaisesRegex(ValueError, "checksum"):
            load_runs(self.root / "hung")

    def test_native_reader_uses_source_fingerprint_instead_of_missing_commit(self):
        path = self.write_hung()
        record = json.loads(path.read_text(encoding="utf-8"))
        code = {"git_commit": None, "source_sha256": {"src/model.py": "a" * 64}}
        record["code"] = code
        path.write_text(json.dumps(record), encoding="utf-8")
        self.assertRegex(load_runs(self.root / "hung")[0]["meta"]["source_commit"], r"^sha256:[0-9a-f]{64}$")
        code["source_sha256"]["src/model.py"] = "false hash"
        path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "source fingerprint"):
            load_runs(self.root / "hung")

    def test_unavailable_native_run_is_reported(self):
        self.write()
        self.write_hung(status="blocked")
        generate_report(self.root, self.root / "report", make_plots=False)
        self.assertIn("Unavailable runs", (self.root / "report/summary.md").read_text())
        with self.assertRaises(ValueError):
            load_runs(self.root, require_complete=True)

    def test_native_lower_scores_and_threshold_normalize_together(self):
        path = self.write_hung()
        record = json.loads(path.read_text())
        record["model"]["score_direction"] = "lower"
        record.update(threshold=-0.5, threshold_source="train")
        score_path = path.with_name("validation_scores.npz")
        np.savez_compressed(score_path, row_indices=[4, 7, 9, 11], y_true=[1, 1, 0, 1],
                            scores=[0.9, 0.8, 0.7, 0.1], raw_scores=[-0.9, -0.8, -0.7, -0.1])
        record["scores_sha256"] = file_sha256(score_path)
        path.write_text(json.dumps(record), encoding="utf-8")
        run = load_runs(self.root / "hung")[0]
        self.assertEqual(run["meta"]["threshold"], 0.5)
        examples, _ = select_examples(run)
        self.assertEqual([e["category"] for e in examples], ["TP", "TP", "FP", "FN"])

    def test_native_saved_metrics_must_match_scores(self):
        path = self.write_hung()
        path.with_name("metrics.json").write_text('{"ap": 0, "roc_auc": 0}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "disagrees with scores"):
            load_runs(self.root / "hung")

    def test_complete_native_run_requires_metrics_file(self):
        path = self.write_hung()
        path.with_name("metrics.json").unlink()
        with self.assertRaisesRegex(ValueError, "missing metrics.json"):
            load_runs(self.root / "hung")

    def test_current_runner_timing_and_named_features(self):
        path = self.write_hung()
        record = json.loads(path.read_text())
        record["timings_seconds"]["fit_plus_score"] = 1.5
        record["split_content_sha256"] = "a" * 64
        record["retained_feature_names"] = ["Torque [Nm]"]
        score_path = path.with_name("validation_scores.npz")
        np.savez_compressed(score_path, row_indices=[4, 7, 9, 11], y_true=[1, 1, 0, 1],
                            scores=[0.9, 0.8, 0.7, 0.1], raw_scores=[0.9, 0.8, 0.7, 0.1],
                            X_validation=[[1], [2], [3], [4]])
        record["scores_sha256"] = file_sha256(score_path)
        path.write_text(json.dumps(record), encoding="utf-8")
        run = load_runs(self.root / "hung")[0]
        self.assertEqual(run["meta"]["split_content_sha256"], "a" * 64)
        self.assertTrue(run["meta"]["saved_metrics_verified"])
        self.assertEqual(run["rows"][0]["x__Torque [Nm]"], "1")
        record["timings_seconds"]["fit_plus_score"] = 9
        path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "fit_plus_score"):
            load_runs(self.root / "hung")

    def test_portable_split_identity_allows_different_zip_headers(self):
        self.write(split_content_sha256="a" * 64)
        self.write("raw/lof", model="lof", split_id="different-file-hash", split_content_sha256="a" * 64)
        self.assertEqual(len(load_runs(self.root / "raw")), 2)

    def test_winning_branch_explanation_matches_score(self):
        reference = np.array([[0, -100], [1, 0], [2, 1], [3, 2], [4, 3], [5, 4], [6, 5], [100, 6]])
        model = ECODPaper().fit(reference)
        explanation = explain_ecod(model, reference)
        np.testing.assert_allclose(explanation["contributions"].sum(axis=1), model.decision_function(reference))
        self.assertEqual(explanation["branch"][-1], "right")


if __name__ == "__main__":
    unittest.main()
