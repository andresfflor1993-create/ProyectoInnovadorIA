"""Simulador por lotes de impacto normativo (P18)."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from engine.models import ImpactDiff, SimulationSummary
from engine.rules_engine import RulesEngine

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_DIR = REPO_ROOT / "spec"


def load_synthetic_cohort(path: Path | str | None = None) -> list[dict[str, Any]]:
    cohort_path = Path(path) if path else SPEC_DIR / "affiliates_synthetic.json"
    with cohort_path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    return list(data.get("affiliates", []))


def simulate_impact(
    base_engine: RulesEngine,
    compare_engine: RulesEngine,
    cohort: list[dict[str, Any]] | None = None,
    overrides_applied: dict[str, Any] | None = None,
) -> SimulationSummary:
    """Compara una cohorte sintética entre dos motores/versiones de reglas."""
    affiliates = cohort if cohort is not None else load_synthetic_cohort()

    base_dist: Counter[str] = Counter()
    compare_dist: Counter[str] = Counter()
    matrix: Counter[str] = Counter()
    rules_counter: Counter[str] = Counter()

    diffs: list[ImpactDiff] = []
    total_changed = 0
    regime_transitions = 0
    trans_base = 0
    trans_compare = 0
    net_delta = 0.0
    disp_base = 0
    disp_compare = 0

    for aff in affiliates:
        res_b = base_engine.evaluate(aff)
        res_c = compare_engine.evaluate(aff)

        base_dist[res_b.regime] += 1
        compare_dist[res_c.regime] += 1

        if res_b.in_transition:
            trans_base += 1
        if res_c.in_transition:
            trans_compare += 1

        if res_b.has_disposition_risk:
            disp_base += 1
        if res_c.has_disposition_risk:
            disp_compare += 1

        regime_changed = res_b.regime != res_c.regime
        split_changed = (
            res_b.contribution_split.colpensiones_monthly_cop
            != res_c.contribution_split.colpensiones_monthly_cop
            or res_b.contribution_split.accai_monthly_cop
            != res_c.contribution_split.accai_monthly_cop
        )
        benefit_delta = round(
            res_c.estimated_monthly_benefit_cop - res_b.estimated_monthly_benefit_cop, 2
        )
        benefit_changed = benefit_delta != 0.0
        disp_changed = res_b.has_disposition_risk != res_c.has_disposition_risk

        changed = regime_changed or split_changed or benefit_changed or disp_changed

        responsible: list[str] = []
        reasons: list[str] = []

        if res_b.cutoff_date != res_c.cutoff_date and res_b.in_transition != res_c.in_transition:
            responsible.append("R-075")
            responsible.append("R-094")
            reasons.append(
                f"Cambio de fecha de corte ({res_b.cutoff_date} → {res_c.cutoff_date}) "
                f"modifica estado de transición."
            )
        if split_changed or (
            base_engine.parameters.get("umbral_smmlv")
            != compare_engine.parameters.get("umbral_smmlv")
            and aff.get("salary_smmlv", 0) > min(
                float(base_engine.parameters.get("umbral_smmlv", 2.3)),
                float(compare_engine.parameters.get("umbral_smmlv", 2.3)),
            )
        ):
            responsible.append("R-019")
            reasons.append(
                f"Cambio de umbral ({base_engine.parameters.get('umbral_smmlv')} → "
                f"{compare_engine.parameters.get('umbral_smmlv')} SMMLV) redistribuye el aporte "
                "entre Colpensiones y ACCAI."
            )
        if regime_changed:
            regime_transitions += 1
            matrix[f"{res_b.regime} -> {res_c.regime}"] += 1
            if not reasons:
                reasons.append(f"Cambio de régimen: {res_b.regime_label} → {res_c.regime_label}.")
        if disp_changed:
            responsible.append("R-036-D")
            reasons.append("Cambia la afectación por disposiciones devueltas.")

        for r in set(responsible):
            rules_counter[r] += 1

        if changed:
            total_changed += 1
            net_delta += benefit_delta

        explanation = " ".join(reasons) if reasons else "Sin cambios en régimen ni distribución."

        diffs.append(
            ImpactDiff(
                affiliate_id=str(aff.get("id", "")),
                name=str(aff.get("label", aff.get("id", ""))),
                age=int(aff.get("age", 0)),
                sex=str(aff.get("sex", "")),
                weeks_contributed=int(aff.get("weeks_total", 0)),
                salary_smmlv=float(aff.get("salary_smmlv", 0.0)),
                base_regime=res_b.regime,
                base_regime_label=res_b.regime_label,
                compare_regime=res_c.regime,
                compare_regime_label=res_c.regime_label,
                regime_changed=regime_changed,
                base_in_transition=res_b.in_transition,
                compare_in_transition=res_c.in_transition,
                base_benefit_cop=res_b.estimated_monthly_benefit_cop,
                compare_benefit_cop=res_c.estimated_monthly_benefit_cop,
                benefit_delta_cop=benefit_delta,
                base_colpensiones_cop=res_b.contribution_split.colpensiones_monthly_cop,
                compare_colpensiones_cop=res_c.contribution_split.colpensiones_monthly_cop,
                base_accai_cop=res_b.contribution_split.accai_monthly_cop,
                compare_accai_cop=res_c.contribution_split.accai_monthly_cop,
                base_disposition_risk=res_b.has_disposition_risk,
                compare_disposition_risk=res_c.has_disposition_risk,
                changed=changed,
                responsible_rules=sorted(set(responsible)),
                explanation=explanation,
            )
        )

    # Ordenar primero los que cambian de régimen y luego por magnitud del delta
    diffs.sort(key=lambda d: (not d.regime_changed, not d.changed, -abs(d.benefit_delta_cop)))

    return SimulationSummary(
        base_version=base_engine.ruleset_version,
        compare_version=compare_engine.ruleset_version,
        overrides_applied=overrides_applied or dict(compare_engine.overrides),
        total_evaluated=len(affiliates),
        total_changed=total_changed,
        regime_transitions_count=regime_transitions,
        transition_entries_base=trans_base,
        transition_entries_compare=trans_compare,
        transition_delta=trans_compare - trans_base,
        net_monthly_benefit_delta_cop=round(net_delta, 2),
        affected_by_dispositions_base=disp_base,
        affected_by_dispositions_compare=disp_compare,
        base_regime_distribution=dict(base_dist),
        compare_regime_distribution=dict(compare_dist),
        transition_matrix=dict(matrix),
        responsible_rules_summary=dict(rules_counter),
        diffs=diffs,
    )
