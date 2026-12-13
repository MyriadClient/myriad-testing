import runpy
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

cli = runpy.run_path(str(Path(__file__).with_name("myriad-test")))


def result(status):
    return dict(id='demo/"case"', detail="a < b & c", millis=5, ticks=1, outcome=status,
                ok=status not in ("FAIL", "ERROR"), skipped=status == "SKIP",
                flags=["example (x1)"] if status in ("FLAG", "FAIL") else [])


class ResultTest(unittest.TestCase):
    def report(self, results, done=True):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "report.xml")
            cli["write_junit"](path, results, done)
            return ET.parse(path).getroot()

    def test_flagged_pass_and_assertion_failure_with_flags(self):
        suite = self.report([result(s) for s in ("PASS", "FLAG", "SKIP", "FAIL", "ERROR")])
        self.assertEqual(suite.attrib, dict(name="myriad", tests="5", failures="1", skipped="1", errors="1"))
        self.assertIsNone(suite[1].find("failure"))
        self.assertEqual(suite[1].findtext("system-out"), "example (x1)")
        self.assertEqual(suite[3].find("failure").get("message"), "a < b & c")
        self.assertEqual(suite[3].findtext("system-out"), "example (x1)")

    def test_incomplete_run_is_an_error(self):
        suite = self.report([result("PASS")], done=False)
        self.assertEqual(suite.get("errors"), "1")
        self.assertEqual(suite.get("tests"), "2")

    def test_older_runner_failure_is_preserved(self):
        old = result("FAIL")
        del old["outcome"]
        self.assertEqual(cli["outcome"](old), "FAIL")
