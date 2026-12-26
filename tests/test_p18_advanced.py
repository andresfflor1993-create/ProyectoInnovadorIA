"""Pruebas unitarias para las 6 funcionalidades avanzadas de P18."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from engine.advanced import (
    analyze_normative_text,
    build_signed_dossier,
    compute_sensitivity,
    parse_and_validate_cohort_csv,
    run_whatif_golden_cases,
    verify_dossier,
)
from engine.rules_engine import RulesEngine
from engine.simulator import load_synthetic_cohort
from engine.versioning import VersioningManager

SPEC_DIR = REPO_ROOT / "spec"


class TestP18AdvancedFeatures(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.engine_v1 = RulesEngine(SPEC_DIR / "rules_v1.json", SPEC_DIR / "dispositions.json")
        cls.cohort = load_synthetic_cohort()
        with (SPEC_DIR / "golden_cases.json").open("r", encoding="utf-8") as fh:
            cls.sample_aff = json.load(fh)["golden_cases"][0]["affiliate"]

    def test_radar_detects_umbral_date_and_disposition(self) -> None:
        text = (
            "La Corte evalúa ajustar el umbral a 3.0 SMMLV en los artículos 19 y 36, "
            "con fecha de corte al 2028-04-01."
        )
        res = analyze_normative_text(text, self.engine_v1)
        self.assertEqual(res["detected_overrides"].get("umbral_smmlv"), 3.0)
        self.assertEqual(res["detected_overrides"].get("fecha_corte_reforma"), "2028-04-01")
        self.assertGreaterEqual(len(res["affected_dispositions"]), 1)
        self.assertEqual(res["severity"], "alta")

    def test_dossier_sign_and_tamper_detection(self) -> None:
        dossier = build_signed_dossier(self.engine_v1, self.sample_aff, cutoff_date="2025-07-01")
        self.assertTrue(verify_dossier(dossier, self.engine_v1)["valid"])

        tampered = dict(dossier)
        tampered["estimated_monthly_benefit_cop"] = 9999999
        report = verify_dossier(tampered, self.engine_v1)
        self.assertFalse(report["valid"])
        self.assertFalse(report["dossier_hash_match"])

    def test_whatif_golden_cases(self) -> None:
        base = run_whatif_golden_cases(self.engine_v1, {})
        self.assertEqual(base["total"], 40)
        self.assertEqual(base["passed"], 40)
        self.assertEqual(base["broken_count"], 0)

        changed_eng = self.engine_v1.with_overrides({"umbral_smmlv": 1.0})
        changed = run_whatif_golden_cases(changed_eng, {"umbral_smmlv": 1.0})
        self.assertEqual(changed["total"], 40)
        self.assertGreaterEqual(changed["broken_count"], 0)

    def test_sensitivity_curve_and_breakpoints(self) -> None:
        res = compute_sensitivity(self.engine_v1, self.cohort, min_umbral=1.5, max_umbral=3.5, step=0.5)
        self.assertEqual(len(res["points"]), 5)
        self.assertEqual(res["cohort_size"], len(self.cohort))
        self.assertGreater(res["breakpoints_count"], 0)

    def test_cohort_csv_validation_and_alerts(self) -> None:
        csv_text = (
            "id,age,sex,weeks_total,salary_smmlv\n"
            "C-001,52,F,800,3.2\n"
            "C-001,52,F,800,3.2\n"
            "C-002,115,X,1200,2.5\n"
        )
        res = parse_and_validate_cohort_csv(csv_text)
        self.assertEqual(res["valid_count"], 2)
        self.assertGreaterEqual(res["alerts_count"], 2)

    def test_create_draft_version_isolated(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vm = VersioningManager(audit_path=Path(td) / "audit.json")
            rec, entry = vm.create_draft_version(
                label="Borrador Radar Test",
                description="Test",
                overrides={"umbral_smmlv": 3.2},
                actor="radar.test",
            )
            self.assertEqual(rec.status, "borrador")
            self.assertEqual(rec.overrides.get("umbral_smmlv"), 3.2)
            self.assertEqual(entry.action, "draft_created")


if __name__ == "__main__":
    unittest.main()
