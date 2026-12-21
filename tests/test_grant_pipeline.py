"""Exercise a first run and a cache-only rerun without querying external services."""

import json
import os
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def response(payload):
    return subprocess.CompletedProcess([], 0, json.dumps(payload))


class GrantPipelineTests(unittest.TestCase):
    def test_first_run_and_resume(self):
        with tempfile.TemporaryDirectory() as directory:
            previous = Path.cwd()
            try:
                os.chdir(directory)
                self.run_pipeline()
            finally:
                os.chdir(previous)

    def run_pipeline(self):
        Path("data").mkdir()
        grant = {
            "Award ID": "HL000001",
            "Activity Code": "R01",
            "Current Status": "Disrupted",
            "Grant Title": "Cardiac development",
            "Grant Abstract": "Single-cell analysis",
            "Most Recent Full Award Number": "1R01HL000001",
        }
        pd.DataFrame([grant, grant]).to_csv("data/nih-grants-all.csv", index=False)
        award = {
            "core_project_num": "R01HL000001",
            "project_num": "1R01HL000001",
            "fiscal_year": 2024,
            "is_active": False,
        }
        responses = [
            response({"results": [award], "meta": {"total": 1}}),
            response({"esearchresult": {"idlist": []}}),
            response({"esearchresult": {"idlist": ["42"]}}),
        ]
        with (
            patch("time.sleep"),
            patch("subprocess.run", side_effect=responses) as requests,
        ):
            for _ in range(2):
                for script in (
                    "fetch_nih_awards_batch",
                    "fetch_publication_links",
                    "merge_grant_records",
                ):
                    runpy.run_path(str(SCRIPTS / f"{script}.py"))
                self.assertEqual(requests.call_count, 3)
                rows = pd.read_pickle("data/scored.pkl")
                self.assertEqual(rows["Award ID"].tolist(), ["HL000001"])
                self.assertTrue(rows.loc[0, "orphaned"])
                self.assertEqual(rows.loc[0, "n_geo"], 1)
                self.assertEqual(rows.loc[0, "n_pmid"], 0)
