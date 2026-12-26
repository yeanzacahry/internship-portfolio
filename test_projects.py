import unittest
import tempfile
from pathlib import Path
import pandas as pd
from api_diagnostics import probe, local_mock
from video_analytics import clean, summarize, run

class ProbeTest(unittest.TestCase):
    def test_mock_scenarios(self):
        cases={"ok":"ok","auth":"authentication","forbidden":"permission","rate":"rate_limit","server":"server_error","bad":"invalid_response","slow":"timeout"}
        with local_mock() as base:
            for case, expected in cases.items():
                with self.subTest(case=case):
                    self.assertEqual(probe(base+"/"+case,"demo","OK",timeout=.1 if case=="slow" else 3).outcome,expected)
    def test_unsafe_plaintext_key(self):
        with self.assertRaises(ValueError):
            probe("http://example.com","demo","OK","placeholder")

class ContentTest(unittest.TestCase):
    def test_clean_and_metrics(self):
        a=pd.DataFrame([
            ["a","games",100,10,5,50,18],
            ["b","games",300,15,0,80,19],
            ["a","games",20,5,2,50,18],
            ["bad","life",0,3,0,50,12],
        ],columns=["video_id","category","views","likes","comments","duration_seconds","published_hour"])
        out=clean(a)
        self.assertEqual(len(out),2)
        self.assertAlmostEqual(summarize(out).loc["games","weighted_engagement"],30/400)
    def test_missing_fields(self):
        with self.assertRaises(ValueError):
            clean(pd.DataFrame({"views":[1]}))
    def test_report_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            valid,total=run("synthetic_videos.csv",d)
            self.assertEqual((valid,total),(120,122))
            for name in ("report.html","overview.png","category_metrics.csv","hour_metrics.csv"):
                self.assertTrue((Path(d)/name).stat().st_size>0)

if __name__=="__main__":
    unittest.main()
