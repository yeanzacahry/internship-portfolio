import csv
import subprocess
import tempfile
import unittest
from pathlib import Path
from collections import Counter

from make_demo import generate
from report import read_rows, render

ROOT=Path(__file__).resolve().parent

class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.dir=Path(cls.tmp.name)
        cls.exe=cls.dir/"logger"
        subprocess.run(["gcc","-std=c99","-Wall","-Wextra","-Werror","-pedantic",str(ROOT/"sensor_core.c"),str(ROOT/"sensor_logger.c"),"-o",str(cls.exe)],check=True)
        cls.source=cls.dir/"input.csv"
        generate(cls.source)
        result=subprocess.run([str(cls.exe),str(cls.source)],check=True,capture_output=True,text=True)
        cls.out=cls.dir/"out.csv";cls.out.write_text(result.stdout)
        cls.rows=read_rows(cls.out)
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_fixture_deterministic(self):
        other=self.dir/"repeat.csv"; generate(other)
        self.assertEqual(other.read_bytes(),self.source.read_bytes())

    def test_all_samples_retained(self):
        self.assertEqual(len(self.rows),161)
        self.assertEqual(Counter(r["status"] for r in self.rows),{"ok":158,"gap":1,"invalid_adc":1,"bad_time":1})

    def test_alarm_transitions(self):
        self.assertEqual([(r["sample_ms"],r["event"]) for r in self.rows if r["event"]!="none"],[(4000,"raised"),(13000,"cleared")])

    def test_rejections_do_not_clear_alarm(self):
        for r in (r for r in self.rows if r["status"] in ("invalid_adc","bad_time")):
            self.assertIsNone(r["filtered_mv"])
            self.assertEqual(r["alarm"],1)
            self.assertEqual(r["event"],"none")

    def test_isolated_spike_suppressed(self):
        r=next(r for r in self.rows if r["sample_ms"]==1600)
        self.assertEqual(r["raw_mv"],3300)
        self.assertLess(r["filtered_mv"],1800)
        self.assertEqual(r["alarm"],0)

    def test_report_html(self):
        html=render(self.rows)
        self.assertIn("AI-assisted practice",html)
        self.assertIn("不是实物采集",html)
        self.assertIn('stroke="#087c92"',html)
        self.assertIn("<td>4000</td>",html)

    def test_malformed_csv_fails(self):
        for content in ["time,adc\n0,33\n","sample_ms,adc\n0,abc\n","sample_ms,adc\n4294967296,1\n","sample_ms,adc\n20,10,2\n"]:
            with self.subTest(content=content):
                bad=self.dir/"bad.csv";bad.write_text(content)
                result=subprocess.run([str(self.exe),str(bad)],capture_output=True)
                self.assertEqual(result.returncode,2)
                self.assertTrue(result.stderr)

    def test_report_rejects_corrupted_rows(self):
        bad=self.dir/"bad-output.csv"
        bad.write_text(self.out.read_text().replace("invalid_adc","unknown",1))
        with self.assertRaises(ValueError):
            read_rows(bad)

if __name__=="__main__":
    unittest.main()
