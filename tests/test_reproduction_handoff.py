from pathlib import Path
import unittest

from ecod_lab.evaluation.reproduction_handoff import parse_author_raw_check, parse_reported_table


class ReproductionHandoffTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (Path(__file__).resolve().parents[1] /
                      "reports/sources/reproduction-table4-khanghy.md").read_text(encoding="utf-8")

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
