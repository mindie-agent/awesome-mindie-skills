"""Offline CSV contract tests for the Ascend 950 acceptance skill."""

import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1] / "skills" / "ascend-950-acceptance"
prepare = runpy.run_path(str(ROOT / "scripts" / "prepare.py"))["prepare"]


class AcceptanceTest(unittest.TestCase):
    def test_power(self):
        examples = ROOT / "examples"
        actual = prepare("power", examples / "plan.csv", examples / "readings.csv", True)
        self.assertEqual(actual, json.loads((examples / "power.json").read_text()))

    def test_inventory(self):
        with TemporaryDirectory() as tmp:
            plan, readings = Path(tmp) / "plan.csv", Path(tmp) / "actual.csv"
            plan.write_text("slot,target\na,specB\nb,specB\n")
            readings.write_text("slot,value,healthy\na,specB,\n")
            result = prepare("bin", plan, readings, False)
            self.assertIn("b", result["expected"])
            self.assertNotIn("b", result["observed"])
            self.assertIsNone(result["observed"]["a"]["healthy"])
            self.assertFalse(result["completed"])
            for row in ("c,specB,true", "a,specB,true\na,specB,true", "a,specB,yes"):
                readings.write_text("slot,value,healthy\n" + row)
                with self.assertRaises(ValueError):
                    prepare("bin", plan, readings, True)

    def test_mixed_turbo_targets(self):
        with TemporaryDirectory() as tmp:
            plan = Path(tmp) / "plan.csv"
            plan.write_text("slot,target\na,TurboAffinityEP64\nb,TurboAffinityEP128\n")
            with self.assertRaisesRegex(ValueError, "mixed"):
                prepare("turbo", plan, plan, True)
