from pathlib import Path
import csv
import io
import statistics
import unittest

from ecod_lab.evaluation.reproduction_handoff import parse_author_raw_check, parse_reported_table, verify_trial_csv


class ReproductionHandoffTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (Path(__file__).resolve().parents[1] /
                      "reports/sources/reproduction-table4-khanghy.md").read_text(encoding="utf-8")
        cls.trials = (Path(__file__).resolve().parents[1] /
                      "reports/sources/reproduction-table4-trials.csv").read_text(encoding="utf-8")

    def changed_csv(self, mutate):
        reader = csv.DictReader(io.StringIO(self.trials))
        rows = list(reader)
        mutate(rows)
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=reader.fieldnames)
        writer.writeheader()
        writer.writerows(rows)
        return stream.getvalue()

    def test_csv_aggregation_matches_handoff_without_claiming_raw_audit(self):
        rows = verify_trial_csv(self.trials, parse_reported_table(self.source))
        breastw = next(r for r in rows if (r["dataset"], r["model"]) == ("breastw", "ecod-paper"))
        values = [float(r["roc_auc"]) for r in csv.DictReader(io.StringIO(self.trials))
                  if (r["dataset"], r["model"]) == ("breastw", "ecod-paper")]
        self.assertEqual(breastw["csv_mean"], statistics.mean(values))
        self.assertEqual(breastw["csv_sample_sd"], statistics.stdev(values))
        self.assertNotEqual(breastw["csv_mean"], breastw["reported_mean"])
        self.assertTrue(all(r["table_verified_from_csv_by_phuc"] for r in rows))
        self.assertFalse(any(r["raw_trials_verified_by_phuc"] for r in rows))

    def test_missing_duplicate_or_failed_trials_cannot_publish(self):
        for mutate in (lambda rows: rows.pop(), lambda rows: rows.append(rows[0]),
                       lambda rows: rows[0].update(status="error")):
            with self.subTest(mutate=mutate), self.assertRaises(ValueError):
                verify_trial_csv(self.changed_csv(mutate), parse_reported_table(self.source))

    def test_nonfinite_auc_inconsistent_counts_and_changed_summary_fail(self):
        for mutate in (lambda rows: rows[0].update(roc_auc="nan"),
                       lambda rows: rows[0].update(n_train="326"),
                       lambda rows: rows[0].update(roc_auc="0.1")):
            with self.subTest(mutate=mutate), self.assertRaises(ValueError):
                verify_trial_csv(self.changed_csv(mutate), parse_reported_table(self.source))

    def test_received_table_stays_separate_from_validated_scores(self):
        rows = parse_reported_table(self.source)
        self.assertEqual(len(rows), 25)
        self.assertEqual(sum(row["trials"] for row in rows), 250)
        self.assertTrue(all(row["precision_decimals"] == 3 for row in rows))
        self.assertFalse(any(row["raw_trials_verified_by_phuc"] for row in rows))
        self.assertNotIn("ai4i", {row["dataset"] for row in rows})
        self.assertEqual({row["protocol"] for row in rows}, {"equivalent_to_paper_table4_pool_only"})
        claim = parse_author_raw_check(self.source)
        self.assertEqual(claim["reported_trials"], 250)
        self.assertEqual(claim["reported_max_auc_difference"], 0)
        self.assertEqual(claim["reported_issues"], 0)
        self.assertFalse(claim["independently_verified_by_phuc"])

    def test_incomplete_or_duplicate_handoff_cannot_be_published(self):
        first = next(line for line in self.source.splitlines() if line.startswith("| breastw | ecod-paper |"))
        with self.assertRaisesRegex(ValueError, "25 reported rows"):
            parse_reported_table(self.source.replace(first, "", 1))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            parse_reported_table(self.source + "\n" + first)


if __name__ == "__main__":
    unittest.main()
