"""Regression checks using synthetic awards and donor counts."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import anndata as ad
import numpy as np
import pandas as pd
from scipy import sparse

with patch.object(
    sys, "path", [str(Path(__file__).resolve().parents[1] / "scripts"), *sys.path]
):
    import analyze_af
    from cardio_funnel import summarize
    from grant_cohort import classify_awards


class AtrialTests(unittest.TestCase):
    def test_normalize_before_averaging_and_keep_raw_totals(self):
        for matrix in (np.array, sparse.csr_matrix):
            with self.subTest(matrix=matrix):
                study = ad.AnnData(matrix([[2], [0], [3]]))
                study.var_names = ["NLRP3"]
                study.obs["donor"] = ["one", "one", "two"]
                study.obs["ct"] = "Macrophage"
                study.obs["tot"] = [100, 200, 300]
                mean, detected, counts, size = analyze_af.pseudobulk(study, ["NLRP3"])
                np.testing.assert_array_equal(mean.NLRP3, [100, 100])
                np.testing.assert_array_equal(detected.NLRP3, [0.5, 1])
                np.testing.assert_array_equal(counts.NLRP3, [2, 3])
                np.testing.assert_array_equal(size, [2, 1])
                study.obs["tot"] = [0, 200, 300]
                with self.assertRaisesRegex(ValueError, "library size"):
                    analyze_af.pseudobulk(study, ["NLRP3"])

    def test_unseen_ellinor_label(self):
        study = ad.AnnData(np.ones((2, 1)))
        study.obs["cell_type"] = pd.Categorical(["Macrophages", "Unknown"])
        study.obs["donor_id"] = "one"
        study.obs["af"] = "control"
        study.obs["total_counts"] = 100
        with patch.object(ad, "read_h5ad", return_value=study):
            labels = analyze_af.load("ellinor").obs.ct
        self.assertEqual(labels.tolist(), ["Macrophage", "Other"])

    def test_adjustment_across_genes(self):
        index = pd.MultiIndex.from_product(
            [range(6), ["Macrophage"]], names=["donor", "ct"]
        )
        mean = pd.DataFrame({"NLRP3": range(6), "PYCARD": [1] * 6}, index=index)
        groups = pd.Series(["AF"] * 3 + ["No AF"] * 3)
        rows = analyze_af.compare_groups(mean, groups)
        self.assertEqual([row["p"] for row in rows], [0.1, 1.0])
        self.assertEqual([row["p_bh"] for row in rows], [0.2, 1.0])


class GrantTests(unittest.TestCase):
    def test_award_order_duplicates_and_missing_links(self):
        records = pd.DataFrame(
            {
                "Award ID": ["HL2", "HL2", "HL1", "HL3"],
                "Grant Title": ["heart cardiac heart", "", "other", "other"],
                "Grant Abstract": "",
                "Spending Categories": ["", "", "Heart Disease", "Heart Disease"],
                "Activity Code": ["R01", "R01", "R01", "K12"],
                "Current Status": "Disrupted",
                "Grantee Organization": "Hospital",
                "Funds Remaining Before Disruption": np.nan,
            }
        )
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "awards.csv"
            records.to_csv(path, index=False)
            grants = classify_awards(path)
        scores = grants.iloc[::-1].assign(
            pi="Test", orphaned=True, n_pmid=np.nan, n_geo=0
        )
        report = summarize(grants, scores, {})
        self.assertEqual(report["cardio_all"], 3)
        self.assertEqual([row["id"] for row in report["orphans"]], ["HL2", "HL1"])
        self.assertIsNone(report["orphans"][0]["pmid"])
        self.assertIsNone(report["orphans"][0]["left"])
        self.assertIsNone(
            summarize(grants.assign(cardio=False), scores, {})["cardio_still_cut_pct"]
        )
