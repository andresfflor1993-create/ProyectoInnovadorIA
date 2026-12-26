"""Módulo de funcionalidades avanzadas para P18 — Motor Normativo Pensional.

Implementa de forma determinista y sin dependencias externas:
1. Radar de sentencias y lector de cambios normativos (análisis regex + diff de parámetros).
2. Dossier / dictamen ejecutivo firmado (SHA-256) y verificador de integridad.
3. Mapa de sensibilidad de umbral SMMLV y detección de casos frontera.
4. Simulación What-If de overrides contra los 40 casos dorados.
5. Carga y validación de cohorte CSV anonimizada con alertas de calidad de datos.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from pathlib import Path
from typing import Any

from .rules_engine import RulesEngine
from .simulator import simulate_impact

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_DIR = REPO_ROOT / "spec"

RADAR_SAMPLES: list[dict[str, str]] = [
    {
        "id": "sentencia-umbral-3",
        "title": "Ejemplo 1 — Cambio de umbral a 3.0 SMMLV",
        "text": (
            "La Corte dispone ajustar el umbral del componente de prima media a 3.0 SMMLV "
            "para los artículos 19 y 23 de la Ley 2381 de 2024, y fija fecha de corte "
            "de entrada en vigencia al 2028-04-01."
        ),
    },
    {
        "id": "transicion-flexible",
        "title": "Ejemplo 2 — Flexibilización régimen de transición",
        "text": (
            "Se modifica el régimen de transición (Art. 75): las mujeres requerirán 700 semanas "
            "y los hombres 850 semanas cotizadas para conservar el régimen anterior."
        ),
    },
    {
        "id": "ajuste-art36-tasa",
        "title": "Ejemplo 3 — Revisión Art. 36 y edad de pensión",
        "text": (
            "Respecto del artículo 36 (disposición devuelta) y el artículo 14, se evalúa "
            "un umbral de 2.8 SMMLV y edad de vejez mujer en 58 años, hombre en 63 años."
        ),
    },
]


def _canonical_hash(payload: Any) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def load_golden_cases() -> list[dict[str, Any]]:
    with (SPEC_DIR / "golden_cases.json").open("r", encoding="utf-8") as fh:
        return json.load(fh).get("golden_cases", [])


def load_dispositions() -> list[dict[str, Any]]:
    with (SPEC_DIR / "dispositions.json").open("r", encoding="utf-8") as fh:
        return json.load(fh).get("dispositions", [])


def analyze_normative_text(text: str, base_engine: RulesEngine) -> dict[str, Any]:
    """Analiza texto normativo y detecta parámetros, artículos y disposiciones afectadas."""
    clean = (text or "").strip()
    if not clean:
        raise ValueError("Ingrese el texto de una norma, sentencia o decreto.")

    base_params = base_engine.parameters
    detected_overrides: dict[str, Any] = {}
    changes: list[dict[str, Any]] = []

    def _add_change(param: str, label: str, new_val: Any, evidence: str, article: str) -> None:
        old_val = base_params.get(param)
        if str(old_val) != str(new_val):
            detected_overrides[param] = new_val
            changes.append(
                {
                    "parameter": param,
                    "label": label,
                    "old_value": old_val,
                    "new_value": new_val,
                    "article": article,
                    "evidence": evidence.strip(),
                }
            )

    # 1. Umbral SMMLV
    m_umbral = re.search(
        r"umbral[^\d]{0,40}(\d+(?:[.,]\d+)?)\s*(?:smmlv|smlmv|salarios)",
        clean,
        re.IGNORECASE,
    )
    if m_umbral:
        val = round(float(m_umbral.group(1).replace(",", ".")), 2)
        if 0.5 <= val <= 15.0:
            _add_change("umbral_smmlv", "Umbral Prima Media / ACCAI (SMMLV)", val, m_umbral.group(0), "Art. 19 / Art. 23")

    # 2. Fecha de corte YYYY-MM-DD
    m_date = re.search(r"(?:corte|vigencia)[^\d]{0,45}(\d{4}-\d{2}-\d{2})", clean, re.IGNORECASE)
    if m_date:
        _add_change("fecha_corte_reforma", "Fecha de corte de la reforma", m_date.group(1), m_date.group(0), "Art. 94")

    # 3. Semanas transición mujer / hombre
    m_sem_m = re.search(r"mujer(?:es)?[^\d]{0,30}(\d{3,4})\s*semanas", clean, re.IGNORECASE)
    if m_sem_m:
        val = int(m_sem_m.group(1))
        if 300 <= val <= 1500:
            _add_change("transicion_semanas_mujer", "Semanas transición mujer", val, m_sem_m.group(0), "Art. 75")

    m_sem_h = re.search(r"hombre(?:s)?[^\d]{0,30}(\d{3,4})\s*semanas", clean, re.IGNORECASE)
    if m_sem_h:
        val = int(m_sem_h.group(1))
        if 300 <= val <= 1500:
            _add_change("transicion_semanas_hombre", "Semanas transición hombre", val, m_sem_h.group(0), "Art. 75")

    # 4. Edades de vejez
    m_edad_m = re.search(r"mujer(?:es)?[^\d]{0,25}(\d{2})\s*a[ñn]os", clean, re.IGNORECASE)
    if m_edad_m:
        val = int(m_edad_m.group(1))
        if 50 <= val <= 70:
            _add_change("vejez_edad_mujer", "Edad de pensión mujer", val, m_edad_m.group(0), "Art. 32")

    m_edad_h = re.search(r"hombre(?:s)?[^\d]{0,25}(\d{2})\s*a[ñn]os", clean, re.IGNORECASE)
    if m_edad_h:
        val = int(m_edad_h.group(1))
        if 50 <= val <= 70:
            _add_change("vejez_edad_hombre", "Edad de pensión hombre", val, m_edad_h.group(0), "Art. 32")

    # 5. Artículos mencionados (soporta singular y plural: "artículos 19 y 36")
    art_set: set[int] = set()
    for m_art in re.finditer(r"art(?:[íi]culos?|\.)\s*((?:\d{1,2}(?:\s*(?:,|y|e)\s*)?)+)", clean, re.IGNORECASE):
        for n in re.findall(r"\d{1,2}", m_art.group(1)):
            art_set.add(int(n))
    art_nums = sorted(art_set)
    affected_rules: list[dict[str, str]] = []
    for r in base_engine.rules:
        art_str = str(r.get("law_article", ""))
        matched = any(re.search(rf"\b{n}\b", art_str) for n in art_nums)
        if matched:
            affected_rules.append(
                {
                    "id": r.get("id", ""),
                    "title": r.get("title", ""),
                    "law_article": art_str,
                    "status": r.get("status", ""),
                }
            )

    # 6. Disposiciones devueltas mencionadas
    dispositions = load_dispositions()
    affected_dispositions = [
        {
            "id": d.get("id"),
            "article": d.get("article"),
            "topic": d.get("topic"),
            "risk_level": d.get("risk_level"),
        }
        for d in dispositions
        if any(re.search(rf"\b{n}\b", str(d.get("article", ""))) for n in art_nums)
    ]

    severity = "baja"
    if len(changes) >= 2 or affected_dispositions:
        severity = "alta"
    elif changes or affected_rules:
        severity = "media"

    summary = (
        f"Se detectaron {len(changes)} cambio(s) parametrizable(s), "
        f"{len(affected_rules)} regla(s) relacionada(s) y "
        f"{len(affected_dispositions)} disposición(es) devuelta(s) referenciada(s)."
    )

    return {
        "severity": severity,
        "summary": summary,
        "articles_mentioned": [f"Art. {n}" for n in art_nums],
        "detected_overrides": detected_overrides,
        "changes": changes,
        "affected_rules": affected_rules[:18],
        "affected_dispositions": affected_dispositions,
        "disclaimer": "Análisis preliminar determinista. Requiere revisión jurídica antes de promover a producción.",
    }


def build_signed_dossier(
    engine: RulesEngine,
    affiliate: dict[str, Any],
    cutoff_date: str | None = None,
    calculation_date: str | None = None,
) -> dict[str, Any]:
    """Construye un dictamen ejecutivo firmado con SHA-256 verificable."""
    result = engine.evaluate(
        affiliate,
        cutoff_date=cutoff_date,
        calculation_date=calculation_date,
    ).to_dict()

    core = {
        "schema_version": "p18-dossier-v1",
        "affiliate": affiliate,
        "rule_version": result.get("rule_version"),
        "cutoff_date": result.get("cutoff_date"),
        "calculation_date": result.get("calculation_date"),
        "result_hash": result.get("result_hash"),
        "regime": result.get("regime"),
        "regime_label": result.get("regime_label"),
        "estimated_monthly_benefit_cop": result.get("estimated_monthly_benefit_cop"),
        "contribution_split": result.get("contribution_split"),
        "affected_by_dispositions": [
            d for d in result.get("affected_by_dispositions", []) if d.get("affects_affiliate") is not False
        ],
        "trace_count": len(result.get("trace", [])),
        "trace": result.get("trace", []),
    }
    dossier_hash = _canonical_hash(core)

    return {
        **core,
        "dossier_hash": dossier_hash,
        "disclaimer": "Dictamen generado con datos sintéticos / reglas P18 v0.2 (requiere validación jurídica y actuarial).",
    }


def verify_dossier(dossier: dict[str, Any], engine: RulesEngine) -> dict[str, Any]:
    """Verifica la integridad de un dictamen firmado recalculándolo con el motor."""
    if not isinstance(dossier, dict):
        raise ValueError("Se esperaba un objeto JSON de dictamen.")
    affiliate = dossier.get("affiliate")
    if not isinstance(affiliate, dict):
        raise ValueError("El dictamen no contiene el campo 'affiliate'.")

    provided_dossier_hash = str(dossier.get("dossier_hash", "")).strip()
    provided_result_hash = str(dossier.get("result_hash", "")).strip()

    core = {
        k: dossier.get(k)
        for k in (
            "schema_version",
            "affiliate",
            "rule_version",
            "cutoff_date",
            "calculation_date",
            "result_hash",
            "regime",
            "regime_label",
            "estimated_monthly_benefit_cop",
            "contribution_split",
            "affected_by_dispositions",
            "trace_count",
            "trace",
        )
    }
    recomputed_dossier_hash = _canonical_hash(core)

    recomputed = engine.evaluate(
        affiliate,
        cutoff_date=dossier.get("cutoff_date"),
        calculation_date=dossier.get("calculation_date"),
    ).to_dict()
    recomputed_result_hash = recomputed.get("result_hash", "")

    hash_ok = bool(provided_dossier_hash) and provided_dossier_hash == recomputed_dossier_hash
    calc_ok = bool(provided_result_hash) and provided_result_hash == recomputed_result_hash

    return {
        "valid": hash_ok and calc_ok,
        "dossier_hash_match": hash_ok,
        "result_hash_match": calc_ok,
        "provided_dossier_hash": provided_dossier_hash,
        "recomputed_dossier_hash": recomputed_dossier_hash,
        "provided_result_hash": provided_result_hash,
        "recomputed_result_hash": recomputed_result_hash,
        "message": (
            "Íntegro: el dictamen coincide exactamente con el cálculo determinista."
            if (hash_ok and calc_ok)
            else "Alerta: la firma o el resultado fueron alterados respecto al motor determinista."
        ),
    }


def run_whatif_golden_cases(engine: RulesEngine, overrides: dict[str, Any]) -> dict[str, Any]:
    """Ejecuta los 40 casos dorados con overrides personalizados y reporta cuáles se rompen."""
    golden = load_golden_cases()
    passed = 0
    broken: list[dict[str, Any]] = []
    results: list[dict[str, Any]] = []

    for gc in golden:
        res = engine.evaluate(
            gc.get("affiliate", {}),
            cutoff_date=gc.get("reference_cutoff_date"),
        ).to_dict()
        expected = gc.get("expected_regime")
        actual = res.get("regime")
        ok = actual == expected
        if ok:
            passed += 1
        entry = {
            "id": gc.get("id"),
            "description": gc.get("description", ""),
            "expected_regime": expected,
            "actual_regime": actual,
            "passed": ok,
            "benefit_cop": res.get("estimated_monthly_benefit_cop"),
        }
        results.append(entry)
        if not ok:
            broken.append(entry)

    return {
        "total": len(golden),
        "passed": passed,
        "broken_count": len(broken),
        "overrides_applied": overrides,
        "broken_cases": broken,
        "results": results,
    }


def compute_sensitivity(
    base_engine: RulesEngine,
    cohort: list[dict[str, Any]],
    min_umbral: float = 1.5,
    max_umbral: float = 4.0,
    step: float = 0.25,
) -> dict[str, Any]:
    """Barrido de umbral SMMLV para curva de sensibilidad y detección de casos frontera."""
    points: list[dict[str, Any]] = []
    rules_path = base_engine.rules_path
    cur = min_umbral
    while cur <= max_umbral + 1e-6:
        u = round(cur, 2)
        comp = RulesEngine(rules_path=rules_path, overrides={"umbral_smmlv": u})
        sim = simulate_impact(base_engine=base_engine, compare_engine=comp, cohort=cohort, overrides_applied={"umbral_smmlv": u})
        dist = sim.compare_regime_distribution
        points.append(
            {
                "umbral_smmlv": u,
                "changed_count": sim.total_changed,
                "regime_transitions_count": sim.regime_transitions_count,
                "accai_count": dist.get("pilar_contributivo_ahorro_complementario", 0),
                "prima_media_count": dist.get("pilar_contributivo_prima_media", 0),
            }
        )
        cur += step

    # Detectar casos frontera respecto a los parámetros base
    base_umbral = float(base_engine.parameters.get("umbral_smmlv", 2.3))
    w_m = int(base_engine.parameters.get("transicion_semanas_mujer", 750))
    w_h = int(base_engine.parameters.get("transicion_semanas_hombre", 900))
    breakpoints: list[dict[str, Any]] = []

    for aff in cohort:
        sal = float(aff.get("salary_smmlv", 0))
        weeks = int(aff.get("weeks_at_2027_04_01", aff.get("weeks_total", 0)))
        sex = str(aff.get("sex", "F")).upper()
        target_w = w_m if sex == "F" else w_h
        reasons: list[str] = []
        if abs(sal - base_umbral) <= 0.2:
            reasons.append(f"Salario cerca del umbral ({sal:.1f} vs {base_umbral:.1f} SMMLV)")
        if abs(weeks - target_w) <= 25:
            reasons.append(f"A {abs(weeks - target_w)} sem. de transición ({weeks} vs {target_w})")
        if reasons:
            breakpoints.append(
                {
                    "affiliate_id": aff.get("id", "—"),
                    "age": aff.get("age"),
                    "sex": sex,
                    "salary_smmlv": sal,
                    "weeks_total": weeks,
                    "reason": " · ".join(reasons),
                }
            )

    return {
        "base_umbral": base_umbral,
        "cohort_size": len(cohort),
        "points": points,
        "breakpoints_count": len(breakpoints),
        "breakpoints": breakpoints[:30],
    }


def parse_and_validate_cohort_csv(csv_text: str) -> dict[str, Any]:
    """Valida e importa una cohorte CSV anonimizada reportando alertas de calidad."""
    raw = (csv_text or "").strip()
    if not raw:
        raise ValueError("El contenido CSV está vacío.")

    reader = csv.DictReader(io.StringIO(raw))
    required = {"id", "age", "sex", "weeks_total", "salary_smmlv"}
    headers = {h.strip().lower() for h in (reader.fieldnames or []) if h}
    missing_cols = sorted(required - headers)
    if missing_cols:
        raise ValueError(f"Faltan columnas obligatorias en el CSV: {', '.join(missing_cols)}")

    affiliates: list[dict[str, Any]] = []
    alerts: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for idx, row in enumerate(reader, start=2):
        norm = {str(k).strip().lower(): str(v or "").strip() for k, v in row.items() if k}
        aid = norm.get("id") or f"CSV-{idx:04d}"
        if aid in seen_ids:
            alerts.append({"row": idx, "id": aid, "severity": "alta", "issue": f"ID duplicado: {aid}"})
            continue
        seen_ids.add(aid)

        try:
            age = int(float(norm["age"]))
            weeks = int(float(norm["weeks_total"]))
            salary = float(norm["salary_smmlv"].replace(",", "."))
        except (ValueError, KeyError):
            alerts.append({"row": idx, "id": aid, "severity": "alta", "issue": "Valores numéricos inválidos."})
            continue

        sex = norm.get("sex", "F").upper()
        if sex not in ("F", "M"):
            alerts.append({"row": idx, "id": aid, "severity": "media", "issue": f"Sexo '{sex}' normalizado a 'F'."})
            sex = "F"
        if age < 18 or age > 100:
            alerts.append({"row": idx, "id": aid, "severity": "media", "issue": f"Edad atípica ({age} años)."})
        if weeks < 0 or weeks > 2600:
            alerts.append({"row": idx, "id": aid, "severity": "media", "issue": f"Semanas atípicas ({weeks})."})
        if salary < 0 or salary > 40:
            alerts.append({"row": idx, "id": aid, "severity": "media", "issue": f"Salario atípico ({salary} SMMLV)."})

        affiliates.append(
            {
                "id": aid,
                "label": aid,
                "age": age,
                "sex": sex,
                "children": int(float(norm.get("children") or 0)),
                "weeks_total": weeks,
                "weeks_at_2025_07_01": max(0, weeks - 90),
                "weeks_at_2027_04_01": weeks,
                "weeks_at_2028_04_01": weeks + 52,
                "salary_smmlv": salary,
                "in_poverty_or_vulnerability": norm.get("in_poverty_or_vulnerability", "").lower() in ("true", "1", "si", "sí"),
                "has_pension_bond": norm.get("has_pension_bond", "").lower() in ("true", "1", "si", "sí"),
                "has_individual_account": True,
                "ethnic_or_rural_community": False,
                "evaluation_year": int(float(norm.get("evaluation_year") or 2027)),
            }
        )

    return {
        "valid_count": len(affiliates),
        "alerts_count": len(alerts),
        "alerts": alerts[:50],
        "affiliates": affiliates,
    }
