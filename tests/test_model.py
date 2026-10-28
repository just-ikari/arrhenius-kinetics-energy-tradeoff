"""Regression and analytical tests for the Arrhenius threshold model."""
from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("arrhenius_model", ROOT / "src" / "model.py")
model = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(model)


class ArrheniusModelTests(unittest.TestCase):
    def test_rate_constants_match_source_record_examples(self):
        self.assertAlmostEqual(model.rate(338.0), 2.394014995e-3, places=10)
        self.assertAlmostEqual(model.rate(350.0), 8.421478868e-3, places=10)
        self.assertAlmostEqual(model.rate(396.0), 5.160519771e-1, places=8)

    def test_closed_form_threshold_and_grid_solution_agree(self):
        threshold = model.analytic_threshold(0.90, 600.0)
        self.assertIsNotNone(threshold)
        self.assertAlmostEqual(threshold, 342.4042641927, places=8)
        selected, status = model.optimize(0.90, 600.0)
        self.assertEqual(status, "feasible")
        self.assertEqual(selected, 342.41)
        self.assertLess(model.conversion(342.40, 600.0), 0.90)
        self.assertGreaterEqual(model.conversion(selected, 600.0), 0.90)
        self.assertGreaterEqual(selected - threshold, 0.0)
        self.assertLess(selected - threshold, 0.01)

    def test_sensible_heat_is_the_documented_proxy(self):
        self.assertAlmostEqual(model.heat(342.41), 1.3278, places=8)
        self.assertAlmostEqual(model.heat(342.41, 40.0), 1.7704, places=8)
        self.assertAlmostEqual(model.heat(338.0), 1.1955, places=8)

    def test_analytical_threshold_rejects_invalid_inputs(self):
        self.assertIsNone(model.analytic_threshold(1.0, 600.0))
        self.assertIsNone(model.analytic_threshold(0.9, 0.0))
        self.assertIsNone(model.analytic_threshold(0.9, 600.0, a=0.0))

    def test_script_reproduces_committed_tables_and_figures(self):
        expected_data = [
            "temperature_sweep.csv",
            "selected_scenario.csv",
            "sensitivity_scenarios.csv",
            "heat_capacity_sensitivity.csv",
            "analytical_threshold.csv",
            "kinetic_parameter_stress_test.csv",
        ]
        expected_figures = [
            "conversion_vs_temperature.svg",
            "heating_energy_vs_temperature.svg",
            "rate_constant_vs_temperature.svg",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "src").mkdir()
            shutil.copy2(ROOT / "src" / "model.py", project / "src" / "model.py")
            subprocess.run(
                [sys.executable, str(project / "src" / "model.py")],
                cwd=project, check=True, capture_output=True, text=True, timeout=30,
            )
            for name in expected_data:
                with self.subTest(file=name):
                    self.assertEqual(
                        (project / "data" / name).read_bytes(),
                        (ROOT / "data" / name).read_bytes(),
                    )
            for name in expected_figures:
                with self.subTest(file=name):
                    generated = project / "figures" / name
                    tree = ET.parse(generated)
                    self.assertTrue(tree.getroot().tag.endswith("svg"))
                    svg_text = generated.read_text(encoding="utf-8")
                    self.assertIn("Temperature (K)", svg_text)
                    self.assertGreater(len(list(tree.getroot().iter())), 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
