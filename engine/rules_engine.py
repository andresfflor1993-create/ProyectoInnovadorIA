"""Motor determinístico de cálculo y evaluación normativa (P18).

Principio de diseño (P18 v0.2):
"La IA lee y propone. Una abogada y un actuario aprueban. Un motor sin IA calcula."

- 100% determinístico y reproducible (sin llamadas a LLM ni aleatoriedad).
- Aritmética exacta con ``decimal.Decimal`` y redondeo explícito ``ROUND_HALF_UP``.
- Dos fechas por consulta: fecha de cálculo/hecho y fecha de conocimiento.
- Genera traza completa paso a paso con cita legal literal de ``spec/rules_*.json``.
"""

from __future__ import annotations

import hashlib
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from engine.models import (
    CalculationResult,
    ContributionSplit,
    DispositionImpact,
    RuleEvaluationTrace,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_DIR = REPO_ROOT / "spec"

REGIME_LABELS: dict[str, str] = {
    "regimen_transicion": "Régimen de Transición (Ley 100 completa)",
    "pilar_solidario": "Pilar Solidario (Renta básica)",
    "pilar_semicontributivo": "Pilar Semicontributivo (Renta vitalicia)",
    "pilar_contributivo_prima_media": "Pilar Contributivo — Prima Media (Colpensiones)",
    "pilar_contributivo_ahorro_complementario": (
        "Pilar Contributivo — Prima Media + Ahorro Complementario (ACCAI)"
    ),
}

DISCLAIMER_TEXT = (
    "Información general con datos sintéticos, no es asesoría pensional. "
    "Reglas derivadas de P18 v0.2 (requieren validación jurídica y actuarial)."
)


def _d(val: Any) -> Decimal:
    """Convierte cualquier número o cadena a Decimal exacto."""
    return Decimal(str(val))


def _round_cop(val: Decimal) -> float:
    """Redondeo explícito al peso colombiano más cercano (ROUND_HALF_UP)."""
    return float(val.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _round_2(val: Decimal) -> float:
    return float(val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _round_4(val: Decimal) -> float:
    return float(val.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


class RulesEngine:
    """Motor de evaluación determinístico sobre catálogos de reglas P18."""

    def __init__(
        self,
        rules_path: Path | str | None = None,
        dispositions_path: Path | str | None = None,
        overrides: dict[str, Any] | None = None,
    ) -> None:
        self.rules_path = Path(rules_path) if rules_path else SPEC_DIR / "rules_v1.json"
        self.dispositions_path = (
            Path(dispositions_path) if dispositions_path else SPEC_DIR / "dispositions.json"
        )
        self.raw_ruleset = self._load_json(self.rules_path)
        self.raw_dispositions = self._load_json(self.dispositions_path)
        self.metadata: dict[str, Any] = dict(self.raw_ruleset.get("metadata", {}))
        self.ruleset_version: str = self.metadata.get("ruleset_version", "v1.0-vigente")
        self.base_parameters: dict[str, Any] = dict(self.raw_ruleset.get("parameters", {}))
        self.overrides: dict[str, Any] = dict(overrides or {})
        self.parameters: dict[str, Any] = {**self.base_parameters, **self.overrides}
        self.rules: list[dict[str, Any]] = list(self.raw_ruleset.get("rules", []))
        self.rules_by_id: dict[str, dict[str, Any]] = {r["id"]: r for r in self.rules}
        self.dispositions: list[dict[str, Any]] = list(
            self.raw_dispositions.get("dispositions", [])
        )

    @staticmethod
    def _load_json(path: Path) -> dict[str, Any]:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def with_overrides(self, overrides: dict[str, Any] | None) -> RulesEngine:
        """Devuelve una nueva instancia del motor con parámetros sobrescritos."""
        merged = {**self.overrides, **(overrides or {})}
        return RulesEngine(
            rules_path=self.rules_path,
            dispositions_path=self.dispositions_path,
            overrides=merged,
        )

    def get_weeks_at_cutoff(self, affiliate: dict[str, Any], cutoff_date: str) -> int:
        """Obtiene las semanas cotizadas a la fecha de corte indicada."""
        if affiliate.get("weeks_at_cutoff") is not None:
            return int(affiliate["weeks_at_cutoff"])
        if cutoff_date == "2025-07-01" and affiliate.get("weeks_at_2025_07_01") is not None:
            return int(affiliate["weeks_at_2025_07_01"])
        if cutoff_date == "2027-04-01" and affiliate.get("weeks_at_2027_04_01") is not None:
            return int(affiliate["weeks_at_2027_04_01"])
        if cutoff_date == "2028-04-01" and affiliate.get("weeks_at_2028_04_01") is not None:
            return int(affiliate["weeks_at_2028_04_01"])
        if affiliate.get("weeks_total") is not None:
            return int(affiliate["weeks_total"])
        return int(affiliate.get("weeks_contributed", 0))

    def _get_required_weeks_for_female(self, year: int) -> int:
        table: dict[str, int] = self.parameters.get("vejez_semanas_mujer_por_anio", {})
        if str(year) in table:
            return int(table[str(year)])
        if year < 2025:
            return 1300
        if year > 2036:
            return int(table.get("2036", 1000))
        return 1300

    def _normalize_affiliate(self, affiliate: dict[str, Any]) -> dict[str, Any]:
        """Acepta alias flexibles de campos (spec JSON o entrada de UI)."""
        sex = str(affiliate.get("sex", "M")).upper().strip()
        if sex in ("MUJER", "FEMENINO", "F"):
            sex = "F"
        else:
            sex = "M"

        weeks_total = affiliate.get("weeks_total")
        if weeks_total is None:
            weeks_total = affiliate.get("weeks_contributed", 0)
        weeks_total = int(weeks_total)

        age = int(affiliate.get("age", 35))
        children = int(affiliate.get("children", 0))
        salary_smmlv = float(affiliate.get("salary_smmlv", 1.0))
        in_poverty = bool(
            affiliate.get(
                "in_poverty_or_vulnerability",
                affiliate.get("is_poor_or_vulnerable", False),
            )
        )
        ethnic = bool(
            affiliate.get(
                "ethnic_or_rural_community",
                affiliate.get("is_ethnic_or_peasant", False),
            )
        )
        has_bond = bool(affiliate.get("has_pension_bond", False))
        has_individual = bool(affiliate.get("has_individual_account", salary_smmlv > 2.3))
        double_advisory = bool(
            affiliate.get(
                "double_advisory_completed",
                affiliate.get("has_double_advisory", False),
            )
        )
        eval_year = int(affiliate.get("evaluation_year", 2027))
        uvt_annual = affiliate.get("estimated_pension_uvt_annual")
        if uvt_annual is None:
            smmlv_cop = _d(self.parameters.get("smmlv_cop_referencia", 1423500))
            uvt_cop = _d(self.parameters.get("uvt_cop_referencia", 49799))
            est_monthly_cop = _d(salary_smmlv) * smmlv_cop * _d("0.65")
            uvt_annual = float((est_monthly_cop * Decimal("12")) / uvt_cop)

        return {
            "id": str(affiliate.get("id", "AF-CUSTOM")),
            "label": str(affiliate.get("label", affiliate.get("name", "Afiliado"))),
            "sex": sex,
            "birth_date": affiliate.get("birth_date"),
            "age": age,
            "children": children,
            "weeks_total": weeks_total,
            "weeks_at_2025_07_01": affiliate.get("weeks_at_2025_07_01"),
            "weeks_at_2027_04_01": affiliate.get("weeks_at_2027_04_01"),
            "weeks_at_2028_04_01": affiliate.get("weeks_at_2028_04_01"),
            "weeks_at_cutoff": affiliate.get("weeks_at_cutoff"),
            "salary_smmlv": salary_smmlv,
            "in_poverty_or_vulnerability": in_poverty,
            "has_individual_account": has_individual,
            "has_pension_bond": has_bond,
            "ethnic_or_rural_community": ethnic,
            "estimated_pension_uvt_annual": float(uvt_annual),
            "transfer_request_date": affiliate.get("transfer_request_date"),
            "double_advisory_completed": double_advisory,
            "evaluation_year": eval_year,
            "regime_history": str(affiliate.get("regime_history", "RPM")),
        }

    def _compute_contribution_split(self, salary_smmlv_raw: float) -> ContributionSplit:
        p = self.parameters
        umbral = _d(p.get("umbral_smmlv", 2.3))
        tope = _d(p.get("tope_cotizacion_smmlv", 25.0))
        smmlv_cop = _d(p.get("smmlv_cop_referencia", 1423500))
        tasa_total = _d(p.get("tasa_cotizacion_total", 0.16))
        emp_share = _d(p.get("tasa_cotizacion_empleador_share", 0.75))
        wrk_share = _d(p.get("tasa_cotizacion_trabajador_share", 0.25))

        sol_umbral = _d(p.get("umbral_aporte_solidario_smmlv", 4.0))
        sol_sup = _d(p.get("umbral_aporte_solidario_superior_smmlv", 19.0))
        sol_min = _d(p.get("tasa_aporte_solidario_min", 0.015))
        sol_max = _d(p.get("tasa_aporte_solidario_max", 0.03))

        dist_cta = _d(p.get("dist_sobre_umbral_cuenta_individual", 0.132))
        dist_fap = _d(p.get("dist_sobre_umbral_fondo_ahorro", 0.01))
        dist_adm = _d(p.get("dist_sobre_umbral_admin_max", 0.008))
        dist_seg = _d(p.get("dist_sobre_umbral_seguros_max", 0.01))

        base_smmlv = max(Decimal("0"), _d(salary_smmlv_raw))
        capped_smmlv = min(base_smmlv, tope)
        colp_base_smmlv = min(capped_smmlv, umbral)
        accai_base_smmlv = max(Decimal("0"), capped_smmlv - umbral)

        base_cop = capped_smmlv * smmlv_cop
        colp_base_cop = colp_base_smmlv * smmlv_cop
        accai_base_cop = accai_base_smmlv * smmlv_cop

        colp_monthly = colp_base_cop * tasa_total
        accai_monthly = accai_base_cop * tasa_total
        total_mandatory = colp_monthly + accai_monthly

        if capped_smmlv >= sol_sup:
            sol_rate = sol_max
        elif capped_smmlv >= sol_umbral:
            sol_rate = sol_min
        else:
            sol_rate = Decimal("0")

        sol_cop = base_cop * sol_rate
        emp_cop = total_mandatory * emp_share
        wrk_cop = total_mandatory * wrk_share + sol_cop

        if capped_smmlv > Decimal("0"):
            colp_pct = (colp_base_smmlv / capped_smmlv) * Decimal("100")
            accai_pct = (accai_base_smmlv / capped_smmlv) * Decimal("100")
        else:
            colp_pct = Decimal("0")
            accai_pct = Decimal("0")

        breakdown = {
            "cuenta_individual_13_2": _round_cop(accai_base_cop * dist_cta),
            "fondo_ahorro_1_0": _round_cop(accai_base_cop * dist_fap),
            "administracion_max_0_8": _round_cop(accai_base_cop * dist_adm),
            "seguros_invalidez_muerte_max_1_0": _round_cop(accai_base_cop * dist_seg),
        }

        return ContributionSplit(
            umbral_smmlv=_round_2(umbral),
            base_salary_smmlv=_round_2(base_smmlv),
            capped_salary_smmlv=_round_2(capped_smmlv),
            base_salary_cop=_round_cop(base_cop),
            colpensiones_base_smmlv=_round_2(colp_base_smmlv),
            accai_base_smmlv=_round_2(accai_base_smmlv),
            colpensiones_pct=_round_2(colp_pct),
            accai_pct=_round_2(accai_pct),
            total_contribution_rate_pct=_round_2(tasa_total * Decimal("100")),
            solidarity_fund_rate_pct=_round_2(sol_rate * Decimal("100")),
            employer_contribution_cop=_round_cop(emp_cop),
            worker_contribution_cop=_round_cop(wrk_cop),
            solidarity_contribution_cop=_round_cop(sol_cop),
            total_monthly_contribution_cop=_round_cop(total_mandatory + sol_cop),
            colpensiones_monthly_cop=_round_cop(colp_monthly),
            accai_monthly_cop=_round_cop(accai_monthly),
            accai_breakdown_cop=breakdown,
        )

    def _trace_rule(
        self,
        rule_id: str,
        matched: bool,
        effect: str,
        explanation: str,
        inputs_used: dict[str, Any] | None = None,
    ) -> RuleEvaluationTrace:
        r = self.rules_by_id.get(rule_id, {})
        return RuleEvaluationTrace(
            rule_id=rule_id,
            title=r.get("title", rule_id),
            law_article=r.get("law_article", "N/A"),
            version=r.get("version", self.ruleset_version),
            status=r.get("status", "vigente"),
            matched=matched,
            effect=effect,
            explanation=explanation,
            citation_text=r.get("citation_text", ""),
            inputs_used=inputs_used or {},
        )

    def _check_dispositions(
        self,
        aff: dict[str, Any],
        in_transition: bool,
        umbral_smmlv: float,
    ) -> list[DispositionImpact]:
        """Evalúa si cada una de las 9 disposiciones devueltas afecta al afiliado."""
        impacts: list[DispositionImpact] = []
        sal = aff["salary_smmlv"]
        above_threshold = (not in_transition) and (
            sal > umbral_smmlv or aff["has_individual_account"]
        )
        uvt_threshold = float(self.parameters.get("impuesto_pension_uvt_umbral", 1000))

        for disp in self.dispositions:
            did = disp["id"]
            affects = False
            reason = "No aplica al perfil actual del afiliado."

            if did == "DISP-01":  # Art. 11 inciso 4
                if not in_transition and above_threshold:
                    affects = True
                    reason = "Afiliado con aportes/cuenta en el componente de ahorro individual."
            elif did == "DISP-02":  # Art. 14 bonos pensionales
                if aff["has_pension_bond"]:
                    affects = True
                    reason = "El afiliado reporta bono pensional pendiente o histórico."
            elif did == "DISP-03":  # Art. 19 literal k
                if not in_transition and sal > umbral_smmlv:
                    affects = True
                    reason = f"Ingreso base ({sal} SMMLV) supera el umbral ({umbral_smmlv} SMMLV)."
            elif did == "DISP-04":  # Art. 23 parágrafo transitorio
                if not in_transition and sal > umbral_smmlv:
                    affects = True
                    reason = "Cotización sobre el umbral sujeta a comisión de administradora (ACCAI)."
            elif did == "DISP-05":  # Art. 36 reducción semanas por hijos
                if not in_transition and aff["sex"] == "F" and aff["children"] > 0:
                    affects = True
                    reason = (
                        f"Mujer con {aff['children']} hijo(s): podría reducir hasta "
                        f"{min(aff['children'], 3) * 50} semanas según decisión de la Corte."
                    )
            elif did == "DISP-06":  # Art. 63 inciso 2 inversión fondo de ahorro
                if not in_transition and sal > umbral_smmlv:
                    affects = True
                    reason = "Parte de la cotización (> umbral) financia el Fondo de Ahorro."
            elif did == "DISP-07":  # Art. 84 numeral 5 impuesto pensiones >= 1000 UVT
                if aff["estimated_pension_uvt_annual"] >= uvt_threshold:
                    affects = True
                    reason = (
                        f"Pensión anual proyectada ({aff['estimated_pension_uvt_annual']:.0f} UVT) "
                        f"≥ umbral tributario ({uvt_threshold:.0f} UVT)."
                    )
            elif did == "DISP-08":  # Art. 92 inciso 1 Fondo de Ahorro
                if not in_transition and sal > umbral_smmlv:
                    affects = True
                    reason = "Aporte sobre umbral alimenta el Fondo de Ahorro del Pilar Contributivo."
            elif did == "DISP-09":  # Art. 93 comunidades étnicas y campesinado
                if aff["ethnic_or_rural_community"]:
                    affects = True
                    reason = "Afiliado pertenece a comunidad étnica o campesina."

            impacts.append(
                DispositionImpact(
                    article=disp["article"],
                    topic=disp["topic"],
                    chamber_result=disp["chamber_result"],
                    status=disp["status"],
                    risk_note=disp["risk_note"],
                    affects_affiliate=affects,
                    reason=reason,
                )
            )
        return impacts

    def evaluate(
        self,
        affiliate_raw: dict[str, Any],
        cutoff_date: str | None = None,
        calculation_date: str | None = None,
        knowledge_date: str | None = None,
    ) -> CalculationResult:
        """Evalúa un afiliado de forma 100% determinística y retorna traza completa."""
        aff = self._normalize_affiliate(affiliate_raw)
        p = self.parameters

        effective_cutoff = cutoff_date or str(p.get("fecha_corte_reforma", "2027-04-01"))
        calc_date = calculation_date or effective_cutoff
        know_date = knowledge_date or str(self.metadata.get("knowledge_date", "2026-12-22"))

        umbral_smmlv = float(p.get("umbral_smmlv", 2.3))
        trans_f = int(p.get("transicion_semanas_mujer", 750))
        trans_m = int(p.get("transicion_semanas_hombre", 900))
        semi_age_f = int(p.get("semicontributivo_edad_mujer", 60))
        semi_age_m = int(p.get("semicontributivo_edad_hombre", 65))
        semi_min = int(p.get("semicontributivo_semanas_min", 300))
        semi_max_excl = int(p.get("semicontributivo_semanas_max_excl", 1000))
        sol_age_f = int(p.get("solidario_edad_mujer", 60))
        sol_age_m = int(p.get("solidario_edad_hombre", 65))
        vejez_age_f = int(p.get("vejez_edad_mujer", 57))
        vejez_age_m = int(p.get("vejez_edad_hombre", 62))
        vejez_weeks_m = int(p.get("vejez_semanas_hombre", 1300))
        red_per_child = int(p.get("reduccion_semanas_por_hijo", 50))
        max_children = int(p.get("max_hijos_reduccion", 3))
        floor_children = int(p.get("piso_semanas_reduccion_hijos", 850))
        smmlv_cop = _d(p.get("smmlv_cop_referencia", 1423500))
        close_transfer = str(p.get("fecha_cierre_traslado", "2026-07-16"))

        weeks_cutoff = self.get_weeks_at_cutoff(aff, effective_cutoff)
        weeks_total = aff["weeks_total"]
        age = aff["age"]
        sex = aff["sex"]
        salary = aff["salary_smmlv"]
        eval_year = aff["evaluation_year"]

        trace: list[RuleEvaluationTrace] = []

        # 1. Marco general y vigencia
        trace.append(
            self._trace_rule(
                "R-003",
                True,
                "contexto_pilares",
                "Se aplica la estructura multipilar de la Ley 2381 de 2024.",
                {"ruleset_version": self.ruleset_version},
            )
        )
        trace.append(
            self._trace_rule(
                "R-094",
                True,
                f"fecha_corte={effective_cutoff}",
                f"Fecha de corte de evaluación establecida en {effective_cutoff}.",
                {"cutoff_date": effective_cutoff, "knowledge_date": know_date},
            )
        )

        # 2. Clasificación de régimen (orden fiel a P18 v0.2 y golden cases)
        req_semi_age = semi_age_f if sex == "F" else semi_age_m
        req_sol_age = sol_age_f if sex == "F" else sol_age_m

        is_semi = age >= req_semi_age and semi_min <= weeks_total < semi_max_excl
        is_solidario = (not is_semi) and age >= req_sol_age and aff["in_poverty_or_vulnerability"] and weeks_total < semi_min

        in_transition = False
        if not is_semi and not is_solidario:
            if sex == "F":
                in_transition = weeks_cutoff >= trans_f
            else:
                in_transition = weeks_cutoff >= trans_m

        # Traza R-075 transición
        if sex == "F":
            trace.append(
                self._trace_rule(
                    "R-075-M",
                    in_transition,
                    "regimen_transicion" if in_transition else "no_aplica_transicion",
                    (
                        f"Mujer con {weeks_cutoff} semanas al corte {effective_cutoff} "
                        f"({'≥' if in_transition else '<'} {trans_f} requeridas)."
                    ),
                    {"sex": sex, "weeks_at_cutoff": weeks_cutoff, "threshold": trans_f},
                )
            )
        else:
            trace.append(
                self._trace_rule(
                    "R-075-H",
                    in_transition,
                    "regimen_transicion" if in_transition else "no_aplica_transicion",
                    (
                        f"Hombre con {weeks_cutoff} semanas al corte {effective_cutoff} "
                        f"({'≥' if in_transition else '<'} {trans_m} requeridas)."
                    ),
                    {"sex": sex, "weeks_at_cutoff": weeks_cutoff, "threshold": trans_m},
                )
            )
        trace.append(
            self._trace_rule(
                "R-075",
                in_transition,
                "LEY_100_COMPLETA" if in_transition else "LEY_2381",
                "Sigue en Ley 100 completa." if in_transition else "Se rige por la estructura de la Ley 2381.",
                {"in_transition": in_transition, "cutoff_date": effective_cutoff},
            )
        )

        # Traza R-076 oportunidad de traslado (si hay fecha de solicitud)
        tr_date = aff.get("transfer_request_date")
        if tr_date:
            in_window = str(tr_date) <= close_transfer and aff["double_advisory_completed"]
            if in_window:
                trace.append(
                    self._trace_rule(
                        "R-076",
                        True,
                        "traslado_oportuno_valido",
                        f"Solicitud de traslado radicada el {tr_date} (≤ {close_transfer}) con doble asesoría.",
                        {"transfer_request_date": tr_date, "close_date": close_transfer},
                    )
                )
            else:
                trace.append(
                    self._trace_rule(
                        "R-076-POST",
                        True,
                        "traslado_fuera_de_plazo",
                        f"Solicitud de traslado del {tr_date} posterior al cierre del {close_transfer} o sin doble asesoría.",
                        {"transfer_request_date": tr_date, "close_date": close_transfer},
                    )
                )

        # Traza R-017 solidario y R-018 semicontributivo
        trace.append(
            self._trace_rule(
                "R-017",
                is_solidario,
                "pilar_solidario" if is_solidario else "no_aplica",
                (
                    f"Cumple requisitos de Pilar Solidario (edad {age} ≥ {req_sol_age}, vulnerabilidad y {weeks_total} < {semi_min} sem)."
                    if is_solidario
                    else "No cumple condiciones acumulativas de Pilar Solidario."
                ),
                {"age": age, "req_age": req_sol_age, "poverty": aff["in_poverty_or_vulnerability"], "weeks": weeks_total},
            )
        )
        semi_rule_id = "R-018-M" if sex == "F" else "R-018-H"
        trace.append(
            self._trace_rule(
                semi_rule_id,
                is_semi,
                "pilar_semicontributivo" if is_semi else "no_aplica",
                (
                    f"Cumple Pilar Semicontributivo (edad {age} ≥ {req_semi_age} y {semi_min} ≤ {weeks_total} < {semi_max_excl} sem)."
                    if is_semi
                    else "No cumple rango de edad/semanas del Pilar Semicontributivo."
                ),
                {"age": age, "req_age": req_semi_age, "weeks": weeks_total},
            )
        )

        # Determinación final del régimen
        if is_semi:
            regime = "pilar_semicontributivo"
        elif is_solidario:
            regime = "pilar_solidario"
        elif in_transition:
            regime = "regimen_transicion"
        elif salary > umbral_smmlv:
            regime = "pilar_contributivo_ahorro_complementario"
        else:
            regime = "pilar_contributivo_prima_media"

        # 3. Distribución de aportes (arts. 19, 20 y 23)
        split = self._compute_contribution_split(salary)
        above_umbral = salary > umbral_smmlv
        trace.append(
            self._trace_rule(
                "R-019" if above_umbral else "R-019-EXACTO",
                True,
                f"prima_media={split.colpensiones_base_smmlv}_accai={split.accai_base_smmlv}",
                (
                    f"Con {salary:.2f} SMMLV: {split.colpensiones_base_smmlv:.2f} SMMLV a Colpensiones "
                    f"y {split.accai_base_smmlv:.2f} SMMLV a ACCAI (umbral {umbral_smmlv:.2f} SMMLV)."
                ),
                {"salary_smmlv": salary, "umbral_smmlv": umbral_smmlv},
            )
        )
        if salary > float(p.get("tope_cotizacion_smmlv", 25.0)):
            trace.append(
                self._trace_rule(
                    "R-019-TOPE",
                    True,
                    "tope_25_smmlv_aplicado",
                    f"El ingreso base ({salary:.2f} SMMLV) supera el tope de 25 SMMLV; se liquida sobre 25 SMMLV.",
                    {"raw_salary": salary, "capped_salary": split.capped_salary_smmlv},
                )
            )
        trace.append(
            self._trace_rule(
                "R-020",
                True,
                f"aporte_total_cop={split.total_monthly_contribution_cop:.0f}",
                f"Aporte obligatorio 16% sobre base cotizable (75% empleador, 25% trabajador).",
                {"total_rate_pct": split.total_contribution_rate_pct},
            )
        )
        if split.solidarity_fund_rate_pct > 0:
            sol_id = "R-020-SOL-MAX" if salary >= float(p.get("umbral_aporte_solidario_superior_smmlv", 19.0)) else "R-020-SOL-MIN"
            trace.append(
                self._trace_rule(
                    sol_id,
                    True,
                    f"aporte_solidario={split.solidarity_fund_rate_pct}%",
                    f"Aplica aporte adicional solidario de {split.solidarity_fund_rate_pct:.2f}% por ingreso ≥ 4 SMMLV.",
                    {"salary_smmlv": salary, "solidarity_rate_pct": split.solidarity_fund_rate_pct},
                )
            )
        if above_umbral and not in_transition:
            for r_id, lbl in (
                ("R-023-C", "cuenta individual 13,2%"),
                ("R-023-D", "fondo de ahorro 1,0%"),
                ("R-023-E", "administración hasta 0,8%"),
                ("R-023-F", "seguros hasta 1,0%"),
            ):
                trace.append(
                    self._trace_rule(
                        r_id,
                        True,
                        lbl,
                        f"Distribución del aporte sobre el umbral ({split.accai_base_smmlv:.2f} SMMLV): {lbl}.",
                        {"accai_base_smmlv": split.accai_base_smmlv},
                    )
                )

        # 4. Requisitos de vejez (art. 32) y reducción por hijos (art. 36)
        required_age = vejez_age_f if sex == "F" else vejez_age_m
        if in_transition:
            required_weeks = 1300
            trace.append(
                self._trace_rule(
                    "R-032-L100",
                    True,
                    f"edad={required_age}_semanas=1300",
                    "En transición aplica requisitos de vejez de la Ley 100 (1.300 semanas en RPM).",
                    {"required_age": required_age, "required_weeks": required_weeks},
                )
            )
        elif sex == "F":
            required_weeks = self._get_required_weeks_for_female(eval_year)
            trace.append(
                self._trace_rule(
                    "R-032-SEM-M",
                    True,
                    f"semanas_exigidas_mujer_{eval_year}={required_weeks}",
                    f"Tabla gradual Art. 32: para mujeres en {eval_year} se exigen {required_weeks} semanas.",
                    {"evaluation_year": eval_year, "required_weeks": required_weeks},
                )
            )
        else:
            required_weeks = vejez_weeks_m
            trace.append(
                self._trace_rule(
                    "R-032-SEM-H",
                    True,
                    f"semanas_exigidas_hombre={required_weeks}",
                    f"Para hombres se exigen {required_weeks} semanas y {required_age} años.",
                    {"required_age": required_age, "required_weeks": required_weeks},
                )
            )

        children_reduction = 0
        if sex == "F" and aff["children"] > 0 and not in_transition:
            raw_red = min(aff["children"], max_children) * red_per_child
            effective_req_if_applied = max(floor_children, required_weeks - raw_red)
            children_reduction = required_weeks - effective_req_if_applied

        eligible_vejez = age >= required_age and weeks_total >= required_weeks
        weeks_missing = max(0, required_weeks - weeks_total)
        trace.append(
            self._trace_rule(
                "R-032-EDAD",
                age >= required_age,
                "edad_cumplida" if age >= required_age else "edad_pendiente",
                f"Edad actual {age} años frente a {required_age} años requeridos.",
                {"age": age, "required_age": required_age, "weeks_missing": weeks_missing},
            )
        )

        # 5. Revisión de las 9 disposiciones devueltas
        disp_impacts = self._check_dispositions(aff, in_transition, umbral_smmlv)
        has_disp_risk = any(d.affects_affiliate for d in disp_impacts)
        for disp, impact in zip(self.dispositions, disp_impacts):
            if impact.affects_affiliate:
                r_ids = disp.get("affected_rules", [])
                for rid in r_ids:
                    trace.append(
                        self._trace_rule(
                            rid,
                            True,
                            "alerta_disposicion_devuelta",
                            impact.reason,
                            {"disposition_id": disp["id"], "status": disp["status"]},
                        )
                    )

        # 6. Estimación referencial de pensión/beneficio mensual (determinística)
        if regime == "pilar_solidario":
            est_smmlv = _d("0.16")  # Renta básica referencial (~223.800 COP)
        elif regime == "pilar_semicontributivo":
            # Proporcional a semanas entre 300 y 999
            ratio = _d(weeks_total) / _d(1300)
            est_smmlv = max(_d("0.20"), min(_d("0.80"), _d(split.capped_salary_smmlv) * ratio * _d("0.65")))
        else:
            # Tasa de reemplazo simplificada Ley 100 / Prima media + componente ahorro
            tasa_reemplazo = _d("0.65")
            if weeks_total > required_weeks:
                extra_blocks = Decimal((weeks_total - required_weeks) // 50)
                tasa_reemplazo = min(_d("0.80"), tasa_reemplazo + extra_blocks * _d("0.015"))
            est_smmlv = max(_d("1.0"), _d(split.capped_salary_smmlv) * tasa_reemplazo)

        est_cop = _round_cop(est_smmlv * smmlv_cop)
        est_smmlv_f = _round_2(est_smmlv)

        summary = (
            f"Clasificado en {REGIME_LABELS[regime]} "
            f"(corte {effective_cutoff}, {weeks_cutoff} semanas al corte). "
            f"Aporte: {split.colpensiones_pct:.1f}% Colpensiones / {split.accai_pct:.1f}% ACCAI."
        )
        if has_disp_risk:
            affected_arts = [d.article for d in disp_impacts if d.affects_affiliate]
            summary += f" Alerta: {len(affected_arts)} disposición(es) devuelta(s) aplicable(s)."

        # Hash determinístico SHA-256 del resultado (sin timestamps volátiles)
        hash_payload = {
            "affiliate_id": aff["id"],
            "rule_version": self.ruleset_version,
            "overrides": self.overrides,
            "cutoff_date": effective_cutoff,
            "knowledge_date": know_date,
            "regime": regime,
            "in_transition": in_transition,
            "effective_weeks_at_cutoff": weeks_cutoff,
            "required_weeks": required_weeks,
            "est_cop": est_cop,
            "colp_cop": split.colpensiones_monthly_cop,
            "accai_cop": split.accai_monthly_cop,
        }
        result_hash = hashlib.sha256(
            json.dumps(hash_payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()

        return CalculationResult(
            affiliate_id=aff["id"],
            rule_version=self.ruleset_version,
            calculation_date=calc_date,
            knowledge_date=know_date,
            cutoff_date=effective_cutoff,
            regime=regime,
            regime_label=REGIME_LABELS[regime],
            in_transition=in_transition,
            eligible_for_old_age_pension=eligible_vejez,
            required_age=required_age,
            required_weeks=required_weeks,
            effective_weeks_at_cutoff=weeks_cutoff,
            weeks_missing_for_pension=weeks_missing,
            children_reduction_weeks_potential=children_reduction,
            estimated_monthly_benefit_cop=est_cop,
            estimated_monthly_benefit_smmlv=est_smmlv_f,
            contribution_split=split,
            affected_by_dispositions=disp_impacts,
            has_disposition_risk=has_disp_risk,
            trace=trace,
            result_hash=result_hash,
            disclaimer=DISCLAIMER_TEXT,
            summary_explanation=summary,
        )
