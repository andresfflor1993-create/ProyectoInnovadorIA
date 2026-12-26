"""Suite de verificación automatizada para P18 (Motor Normativo Pensional).

Cubre:
1. Validez de esquema y datos en `spec/` (reglas v1/v2, 9 disposiciones devueltas,
   cohorte sintética >=200, casos dorados >=30 incluyendo caso Rosa Sec. 5).
2. Evaluación determinística (identidad byte a byte y hash SHA-256).
3. Verificación exacta de todos los casos dorados (`spec/golden_cases.json`).
4. Propiedades matemáticas y de borde del plan de pruebas (Sección 9).
5. Flujo de versionado y segregación maker-checker con huella SHA-256 y cadena de auditoría.
6. Simulador de impacto normativo (v1 vs v2 y overrides personalizados).
7. Pruebas de humo HTTP en vivo sobre `engine/server.py` (API REST + activos estáticos de `web/`).
8. Verificación de sintaxis JS (`node --check web/app.js`).

Uso:
    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from decimal import Decimal
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from engine.rules_engine import RulesEngine  # noqa: E402
from engine.server import create_server  # noqa: E402
from engine.simulator import load_synthetic_cohort, simulate_impact  # noqa: E402
from engine.versioning import VersioningManager, compute_ruleset_fingerprint  # noqa: E402

SPEC_DIR = REPO_ROOT / "spec"
WEB_DIR = REPO_ROOT / "web"

ALLOWED_RULE_STATUSES = {"vigente", "borrador", "en_revision_corte", "devuelta"}
ALLOWED_REGIMES = {
    "regimen_transicion",
    "pilar_solidario",
    "pilar_semicontributivo",
    "pilar_contributivo_prima_media",
    "pilar_contributivo_ahorro_complementario",
}


class TestSpecAndDataValidity(unittest.TestCase):
    """Verifica integridad, esquema y conteos mínimos de los artefactos en spec/."""

    def _load_json(self, filename: str) -> dict[str, Any]:
        path = SPEC_DIR / filename
        self.assertTrue(path.exists(), f"Falta el archivo {path}")
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def test_spec_doc_present(self) -> None:
        spec_doc = REPO_ROOT / "docs" / "P18_SPEC.md"
        self.assertTrue(spec_doc.exists(), "Falta docs/P18_SPEC.md")
        self.assertGreater(spec_doc.stat().st_size, 10_000)

    def test_schema_json_valid(self) -> None:
        schema = self._load_json("schema.json")
        self.assertIsInstance(schema, dict)
        self.assertIn("$schema", schema)
        self.assertIn("properties", schema)

    def test_rules_v1_and_v2_validity(self) -> None:
        required_rule_fields = {
            "id",
            "title",
            "pillar",
            "law_article",
            "status",
            "effective_date",
            "known_since",
            "version",
            "conditions",
            "formula",
            "citation_text",
            "review_notes",
        }
        required_params = {
            "fecha_corte_reforma",
            "umbral_smmlv",
            "tope_cotizacion_smmlv",
            "tasa_cotizacion_total",
            "transicion_semanas_mujer",
            "transicion_semanas_hombre",
            "vejez_edad_hombre",
            "vejez_edad_mujer",
            "vejez_semanas_hombre",
            "vejez_semanas_mujer_por_anio",
            "dist_sobre_umbral_cuenta_individual",
            "dist_sobre_umbral_fondo_ahorro",
            "dist_sobre_umbral_admin_max",
            "dist_sobre_umbral_seguros_max",
        }

        v1 = self._load_json("rules_v1.json")
        v2 = self._load_json("rules_v2_sim.json")

        for name, ruleset in (("rules_v1.json", v1), ("rules_v2_sim.json", v2)):
            self.assertIn("metadata", ruleset, f"{name}: falta metadata")
            self.assertIn("parameters", ruleset, f"{name}: falta parameters")
            self.assertIn("rules", ruleset, f"{name}: falta rules")

            missing_params = required_params - set(ruleset["parameters"].keys())
            self.assertFalse(missing_params, f"{name}: faltan parámetros {missing_params}")

            rules = ruleset["rules"]
            self.assertGreaterEqual(len(rules), 20, f"{name}: se esperaban >=20 reglas")

            seen_ids: set[str] = set()
            for rule in rules:
                missing = required_rule_fields - set(rule.keys())
                self.assertFalse(missing, f"{name} regla {rule.get('id')}: faltan campos {missing}")
                self.assertIn(rule["status"], ALLOWED_RULE_STATUSES)
                self.assertNotIn(rule["id"], seen_ids, f"{name}: id duplicado {rule['id']}")
                seen_ids.add(rule["id"])

            # Distribución Art. 23 debe sumar exactamente 16% (0.16)
            p = ruleset["parameters"]
            dist_sum = (
                Decimal(str(p["dist_sobre_umbral_cuenta_individual"]))
                + Decimal(str(p["dist_sobre_umbral_fondo_ahorro"]))
                + Decimal(str(p["dist_sobre_umbral_admin_max"]))
                + Decimal(str(p["dist_sobre_umbral_seguros_max"]))
            )
            self.assertEqual(dist_sum, Decimal("0.16"), f"{name}: Art. 23 debe sumar 0.16")

        # v2 debe diferir de v1 para permitir simulación de impacto
        self.assertNotEqual(
            v1["parameters"]["umbral_smmlv"],
            v2["parameters"]["umbral_smmlv"],
            "rules_v2_sim.json debe diferir en umbral_smmlv respecto a v1",
        )
        self.assertNotEqual(
            v1["parameters"]["fecha_corte_reforma"],
            v2["parameters"]["fecha_corte_reforma"],
            "rules_v2_sim.json debe diferir en fecha_corte_reforma respecto a v1",
        )

    def test_nine_returned_dispositions(self) -> None:
        data = self._load_json("dispositions.json")
        dispositions = data.get("dispositions", [])
        self.assertEqual(
            len(dispositions),
            9,
            f"Se esperaban exactamente 9 disposiciones devueltas, encontradas: {len(dispositions)}",
        )
        required_fields = {"id", "article", "topic", "chamber_result", "status", "summary", "risk_note"}
        for disp in dispositions:
            missing = required_fields - set(disp.keys())
            self.assertFalse(missing, f"Disposición {disp.get('id')}: faltan campos {missing}")

        articles_text = " ".join(d["article"] for d in dispositions)
        for art in ("11", "14", "19", "23", "36", "63", "84", "92", "93"):
            self.assertIn(art, articles_text, f"Falta artículo {art} entre las 9 disposiciones devueltas")

    def test_affiliates_synthetic_count_and_schema(self) -> None:
        data = self._load_json("affiliates_synthetic.json")
        affiliates = data.get("affiliates", [])
        self.assertGreaterEqual(len(affiliates), 200, "Se requieren >=200 afiliados sintéticos")
        required = {"id", "sex", "age", "weeks_total", "salary_smmlv"}
        sexes = set()
        for aff in affiliates:
            missing = required - set(aff.keys())
            self.assertFalse(missing, f"Afiliado {aff.get('id')}: faltan campos {missing}")
            self.assertIn(aff["sex"], ("F", "M"))
            self.assertGreaterEqual(aff["age"], 18)
            self.assertGreaterEqual(aff["weeks_total"], 0)
            self.assertGreater(aff["salary_smmlv"], 0)
            sexes.add(aff["sex"])
        self.assertEqual(sexes, {"F", "M"})

    def test_golden_cases_count_and_schema(self) -> None:
        data = self._load_json("golden_cases.json")
        cases = data.get("golden_cases", [])
        self.assertGreaterEqual(len(cases), 30, "Se requieren >=30 casos dorados")
        required = {"id", "description", "affiliate", "expected_regime", "expected_rules_applied", "notes"}
        ids = set()
        for gc in cases:
            missing = required - set(gc.keys())
            self.assertFalse(missing, f"Caso dorado {gc.get('id')}: faltan campos {missing}")
            self.assertIn(gc["expected_regime"], ALLOWED_REGIMES)
            ids.add(gc["id"])
        # Verificar inclusión del caso ficticio Rosa (Sección 5)
        rosa_cases = [gc for gc in cases if "rosa" in gc["description"].lower()]
        self.assertGreaterEqual(len(rosa_cases), 3, "Deben incluirse los 3 escenarios de corte de Rosa (Sec. 5)")


class TestDeterministicEngineAndGoldenCases(unittest.TestCase):
    """Verifica determinismo estricto, propiedades matemáticas y 100% de casos dorados."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.engine_v1 = RulesEngine(SPEC_DIR / "rules_v1.json", SPEC_DIR / "dispositions.json")
        cls.engine_v2 = RulesEngine(SPEC_DIR / "rules_v2_sim.json", SPEC_DIR / "dispositions.json")
        with (SPEC_DIR / "golden_cases.json").open("r", encoding="utf-8") as fh:
            cls.golden_cases = json.load(fh)["golden_cases"]

    def test_deterministic_evaluation_byte_identical(self) -> None:
        affiliate = {
            "id": "DET-001",
            "label": "Prueba determinismo",
            "sex": "F",
            "age": 50,
            "children": 2,
            "weeks_total": 711,
            "weeks_at_2027_04_01": 711,
            "salary_smmlv": 3.0,
            "evaluation_year": 2027,
        }
        r1 = self.engine_v1.evaluate(affiliate, cutoff_date="2027-04-01", calculation_date="2027-04-01")
        r2 = self.engine_v1.evaluate(affiliate, cutoff_date="2027-04-01", calculation_date="2027-04-01")

        j1 = json.dumps(r1.to_dict(), sort_keys=True, ensure_ascii=False)
        j2 = json.dumps(r2.to_dict(), sort_keys=True, ensure_ascii=False)
        self.assertEqual(j1, j2, "Dos evaluaciones idénticas deben ser byte a byte iguales")
        self.assertEqual(r1.result_hash, r2.result_hash)
        self.assertEqual(len(r1.result_hash), 64)

        # La traza debe incluir los campos legales clave
        self.assertGreater(len(r1.trace), 0)
        for step in r1.trace:
            self.assertTrue(step.rule_id)
            self.assertTrue(step.law_article)
            self.assertTrue(step.explanation)
            self.assertTrue(step.citation_text)

    def test_all_golden_cases_pass(self) -> None:
        failures: list[str] = []
        passed = 0
        for gc in self.golden_cases:
            cutoff = gc.get("reference_cutoff_date")
            # Usar v2 si el caso dorado refiere específicamente a corte 2028 o Art. 36 vigente
            res = self.engine_v1.evaluate(gc["affiliate"], cutoff_date=cutoff, calculation_date=cutoff)
            expected_regime = gc["expected_regime"]
            if res.regime != expected_regime:
                failures.append(
                    f"{gc['id']}: esperado={expected_regime}, obtenido={res.regime} ({gc['description']})"
                )
                continue

            # Verificar valores esperados clave si existen
            ev = gc.get("expected_values") or {}
            mismatch = False
            if "in_transition" in ev and res.in_transition != ev["in_transition"]:
                failures.append(f"{gc['id']}: in_transition esperado={ev['in_transition']}, obtenido={res.in_transition}")
                mismatch = True
            if "colpensiones_base_smmlv" in ev and abs(res.contribution_split.colpensiones_base_smmlv - ev["colpensiones_base_smmlv"]) > 0.01:
                failures.append(
                    f"{gc['id']}: colpensiones_base_smmlv esperado={ev['colpensiones_base_smmlv']}, "
                    f"obtenido={res.contribution_split.colpensiones_base_smmlv}"
                )
                mismatch = True
            if "accai_base_smmlv" in ev and abs(res.contribution_split.accai_base_smmlv - ev["accai_base_smmlv"]) > 0.01:
                failures.append(
                    f"{gc['id']}: accai_base_smmlv esperado={ev['accai_base_smmlv']}, "
                    f"obtenido={res.contribution_split.accai_base_smmlv}"
                )
                mismatch = True
            if not mismatch:
                passed += 1

        total = len(self.golden_cases)
        self.assertEqual(
            len(failures),
            0,
            f"Casos dorados: {passed}/{total} PASS, {len(failures)} FAIL:\n" + "\n".join(failures),
        )
        self.assertEqual(passed, total)

    def test_contribution_split_and_cap_invariants(self) -> None:
        # CP-05: 3 SMMLV -> 2.3 a prima media, 0.7 a ahorro individual
        res_3 = self.engine_v1.evaluate({"id": "CP-05", "sex": "M", "age": 40, "weeks_total": 300, "salary_smmlv": 3.0})
        split_3 = res_3.contribution_split
        self.assertAlmostEqual(split_3.colpensiones_base_smmlv, 2.3, places=4)
        self.assertAlmostEqual(split_3.accai_base_smmlv, 0.7, places=4)

        # CP-06: 2.3 SMMLV exactos -> 0 a ahorro individual
        res_23 = self.engine_v1.evaluate({"id": "CP-06", "sex": "F", "age": 35, "weeks_total": 200, "salary_smmlv": 2.3})
        self.assertAlmostEqual(res_23.contribution_split.accai_base_smmlv, 0.0, places=4)

        # CP-07: > 25 SMMLV -> tope de 25 SMMLV
        res_30 = self.engine_v1.evaluate({"id": "CP-07", "sex": "M", "age": 45, "weeks_total": 500, "salary_smmlv": 30.0})
        self.assertAlmostEqual(res_30.contribution_split.capped_salary_smmlv, 25.0, places=4)
        self.assertAlmostEqual(
            res_30.contribution_split.colpensiones_base_smmlv + res_30.contribution_split.accai_base_smmlv,
            25.0,
            places=4,
        )


class TestMakerCheckerVersioning(unittest.TestCase):
    """Verifica flujo maker-checker, firmas SHA-256 y cadena de auditoría en archivo temporal."""

    def test_maker_checker_workflow_and_fingerprints(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            audit_file = Path(tmpdir) / "audit_log.json"
            vm = VersioningManager(audit_path=audit_file)

            versions = {v["version_id"]: v for v in vm.list_versions()}
            self.assertIn("v1.0-vigente", versions)
            self.assertIn("v2.0-simulacion", versions)

            fp_v1 = versions["v1.0-vigente"]["sha256_fingerprint"]
            fp_v2 = versions["v2.0-simulacion"]["sha256_fingerprint"]
            self.assertEqual(len(fp_v1), 64)
            self.assertEqual(len(fp_v2), 64)
            self.assertNotEqual(fp_v1, fp_v2, "v1 y v2 deben tener huellas SHA-256 distintas")

            # Cambiar un parámetro override cambia la huella SHA-256
            updated = vm.update_overrides(
                "v2.0-simulacion",
                {"umbral_smmlv": 3.5},
                actor="maker_ana",
                role="actuaria",
                notes="Ajuste de umbral en borrador",
            )
            self.assertNotEqual(updated.sha256_fingerprint, fp_v2)

            # Submit por maker
            rec, entry_sub = vm.transition(
                "v2.0-simulacion",
                action="submit",
                actor="maker_ana",
                role="actuaria",
                notes="Envío a revisión",
            )
            self.assertEqual(rec.status, "en_revision")
            self.assertEqual(entry_sub.to_status, "en_revision")

            # Auto-aprobación (maker == checker) debe bloquearse
            with self.assertRaises(PermissionError):
                vm.transition(
                    "v2.0-simulacion",
                    action="approve",
                    actor="maker_ana",
                    role="juridica",
                    notes="Intento de auto-aprobación",
                )

            # Rol no autorizado debe bloquearse
            with self.assertRaises(PermissionError):
                vm.transition(
                    "v2.0-simulacion",
                    action="approve",
                    actor="otro_usuario",
                    role="operacion",
                    notes="Rol no permitido",
                )

            # Revisor distinto con rol jurídico aprueba correctamente
            approved, entry_app = vm.transition(
                "v2.0-simulacion",
                action="approve",
                actor="abogada_lucia",
                role="juridica",
                notes="Aprobado tras revisión normativa",
            )
            self.assertEqual(approved.status, "aprobada")
            self.assertEqual(approved.reviewed_by, "abogada_lucia")
            self.assertEqual(entry_app.from_status, "en_revision")
            self.assertEqual(entry_app.to_status, "aprobada")

            # Auditoría registra los eventos con hashes válidos
            log = vm.get_audit_log()
            self.assertGreaterEqual(len(log), 5)
            for item in log:
                self.assertEqual(len(item["entry_hash"]), 64)
                self.assertEqual(len(item["sha256_fingerprint"]), 64)

            # Verificar sensibilidad directa de compute_ruleset_fingerprint
            direct_fp = compute_ruleset_fingerprint(SPEC_DIR / "rules_v1.json", {"umbral_smmlv": 2.3})
            changed_fp = compute_ruleset_fingerprint(SPEC_DIR / "rules_v1.json", {"umbral_smmlv": 2.5})
            self.assertNotEqual(direct_fp, changed_fp)


class TestImpactSimulator(unittest.TestCase):
    """Verifica simulación de impacto por lotes v1 vs v2 y con overrides."""

    def test_simulate_v1_vs_v2(self) -> None:
        eng_v1 = RulesEngine(SPEC_DIR / "rules_v1.json", SPEC_DIR / "dispositions.json")
        eng_v2 = RulesEngine(SPEC_DIR / "rules_v2_sim.json", SPEC_DIR / "dispositions.json")
        cohort = load_synthetic_cohort()

        summary = simulate_impact(eng_v1, eng_v2, cohort=cohort)
        data = summary.to_dict()

        self.assertEqual(data["total_evaluated"], len(cohort))
        self.assertGreaterEqual(data["total_evaluated"], 200)
        self.assertGreater(data["total_changed"], 0, "v1 vs v2 debe afectar afiliados")
        self.assertGreater(data["regime_transitions_count"], 0, "v1 vs v2 debe producir transiciones de régimen")
        self.assertEqual(len(data["diffs"]), data["total_evaluated"])

        changed_diffs = [d for d in data["diffs"] if d["changed"]]
        self.assertEqual(len(changed_diffs), data["total_changed"])
        for d in changed_diffs[:10]:
            self.assertTrue(d["explanation"])
            self.assertGreater(len(d["responsible_rules"]), 0)

    def test_simulate_custom_umbral_override(self) -> None:
        eng_v1 = RulesEngine(SPEC_DIR / "rules_v1.json", SPEC_DIR / "dispositions.json")
        eng_low = eng_v1.with_overrides({"umbral_smmlv": 1.5})
        summary = simulate_impact(eng_v1, eng_low, overrides_applied={"umbral_smmlv": 1.5})
        self.assertGreater(summary.total_changed, 0)


class TestLiveHttpApiAndStaticAssets(unittest.TestCase):
    """Levanta engine/server.py en un puerto efímero y prueba todos los endpoints y estáticos."""

    @classmethod
    def setUpClass(cls) -> None:
        import os

        os.environ["P18_QUIET"] = "1"
        cls.server = create_server(host="127.0.0.1", port=0)
        cls.port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def _get(self, path: str) -> tuple[int, bytes, dict[str, str]]:
        req = urllib.request.Request(f"{self.base_url}{path}", method="GET")
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.status, resp.read(), dict(resp.headers)
        except urllib.error.HTTPError as err:
            return err.code, err.read(), dict(err.headers)

    def _post_json(self, path: str, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def test_get_endpoints(self) -> None:
        status, raw, headers = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("Access-Control-Allow-Origin"), "*")
        health = json.loads(raw.decode("utf-8"))
        self.assertEqual(health["status"], "ok")
        self.assertTrue(health["deterministic_no_llm"])
        self.assertEqual(health["dispositions_count"], 9)

        status, raw, _ = self._get("/api/rules?version=v1")
        self.assertEqual(status, 200)
        rules_v1 = json.loads(raw.decode("utf-8"))
        self.assertGreaterEqual(len(rules_v1["rules"]), 20)
        self.assertEqual(len(rules_v1["dispositions"]), 9)

        status, raw, _ = self._get("/api/rules?version=v2")
        self.assertEqual(status, 200)
        rules_v2 = json.loads(raw.decode("utf-8"))
        self.assertNotEqual(
            rules_v1["parameters"]["umbral_smmlv"],
            rules_v2["parameters"]["umbral_smmlv"],
        )

        status, raw, _ = self._get("/api/dispositions")
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(raw.decode("utf-8"))["dispositions"]), 9)

        status, raw, _ = self._get("/api/affiliates?limit=25&offset=0")
        self.assertEqual(status, 200)
        affs = json.loads(raw.decode("utf-8"))
        self.assertGreaterEqual(affs["total"], 200)
        self.assertEqual(len(affs["affiliates"]), 25)

        status, raw, _ = self._get("/api/golden-cases")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(len(json.loads(raw.decode("utf-8"))["golden_cases"]), 30)

        status, raw, _ = self._get("/api/versions")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(len(json.loads(raw.decode("utf-8"))["versions"]), 2)

        status, raw, _ = self._get("/api/audit")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(len(json.loads(raw.decode("utf-8"))["audit_log"]), 2)

    def test_post_evaluate_and_simulate(self) -> None:
        payload = {
            "version": "v1",
            "cutoff_date": "2027-04-01",
            "affiliate": {
                "id": "API-TEST-01",
                "sex": "F",
                "age": 50,
                "children": 2,
                "weeks_total": 711,
                "weeks_at_2027_04_01": 711,
                "salary_smmlv": 3.0,
            },
        }
        s1, d1 = self._post_json("/api/evaluate", payload)
        s2, d2 = self._post_json("/api/evaluate", payload)
        self.assertEqual(s1, 200)
        self.assertEqual(s2, 200)
        self.assertEqual(d1["result_hash"], d2["result_hash"])
        self.assertEqual(d1["regime"], "pilar_contributivo_ahorro_complementario")
        self.assertGreater(len(d1["trace"]), 0)

        s_sim, d_sim = self._post_json("/api/simulate", {"base_version": "v1", "compare_version": "v2"})
        self.assertEqual(s_sim, 200)
        self.assertGreaterEqual(d_sim["total_evaluated"], 200)
        self.assertGreater(d_sim["total_changed"], 0)
        self.assertGreater(d_sim["regime_transitions_count"], 0)

    def test_post_transition_blocks_self_approval(self) -> None:
        # En default versions, v2.0-simulacion tiene created_by="analista_p18"
        status, resp = self._post_json(
            "/api/versions/transition",
            {
                "version_id": "v2.0-simulacion",
                "action": "approve",
                "actor": "analista_p18",
                "role": "juridica",
                "notes": "No debe permitirse",
            },
        )
        self.assertEqual(status, 403)
        self.assertIn("maker-checker", resp.get("error", "").lower())

        # Campos faltantes -> 400
        status_bad, _ = self._post_json("/api/versions/transition", {"version_id": "v2.0-simulacion"})
        self.assertEqual(status_bad, 400)

    def test_static_frontend_and_asset_references(self) -> None:
        status, raw, _ = self._get("/")
        self.assertEqual(status, 200)
        html = raw.decode("utf-8")
        self.assertIn("Motor Normativo Pensional", html)

        # Verificar que todos los <link href> y <script src> locales existan y respondan 200
        refs = re.findall(r'(?:href|src)="([^"]+)"', html)
        local_assets = [r for r in refs if not r.startswith(("http://", "https://", "#", "data:", "mailto:"))]
        self.assertIn("styles.css", local_assets)
        self.assertIn("app.js", local_assets)
        for asset in local_assets:
            asset_path = asset if asset.startswith("/") else f"/{asset}"
            st, body, _ = self._get(asset_path)
            self.assertEqual(st, 200, f"Activo estático faltante o con error: {asset_path} (HTTP {st})")
            self.assertGreater(len(body), 0, f"Activo vacío: {asset_path}")

        # Verificar bloqueo de path traversal
        st_trav, _, _ = self._get("/../engine/server.py")
        self.assertIn(st_trav, (403, 404))


class TestJavaScriptSyntax(unittest.TestCase):
    """Verifica sintaxis válida en web/app.js con node --check."""

    def test_web_app_js_syntax(self) -> None:
        node_bin = shutil.which("node")
        self.assertIsNotNone(node_bin, "Node.js es necesario para node --check")
        proc = subprocess.run(
            [node_bin, "--check", str(WEB_DIR / "app.js")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"Error de sintaxis en web/app.js:\n{proc.stderr}")


if __name__ == "__main__":
    unittest.main()
