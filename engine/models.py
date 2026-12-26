"""Modelos de datos tipados para el Motor Normativo Pensional (P18)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class Rule:
    """Representación ejecutable de una regla normativa."""

    id: str
    title: str
    pillar: str
    law_article: str
    status: str
    effective_date: str
    version: str
    citation_text: str
    conditions: dict[str, Any] = field(default_factory=dict)
    parameters: dict[str, Any] = field(default_factory=dict)
    review_notes: str = ""
    known_from: str = ""
    is_returned_disposition: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Affiliate:
    """Datos mínimos seudonimizados de un afiliado para evaluación."""

    id: str
    name: str
    age: int
    sex: str  # "F" o "M"
    weeks_contributed: int
    salary_smmlv: float
    children: int = 0
    regime_history: str = "RPM"  # "RPM", "RAIS", "NINGUNO", "MIXTO"
    birth_date: str | None = None
    weeks_at_2025_07_01: int | None = None
    weeks_at_2027_04_01: int | None = None
    weeks_at_cutoff: int | None = None
    is_poor_or_vulnerable: bool = False
    is_ethnic_or_peasant: bool = False
    has_double_advisory: bool = False
    colombia_residence_years: int = 10
    calculation_date: str = "2027-04-01"
    knowledge_date: str = "2026-12-22"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class RuleEvaluationTrace:
    """Paso individual en la traza determinística de evaluación."""

    rule_id: str
    title: str
    law_article: str
    version: str
    status: str
    matched: bool
    effect: str
    explanation: str
    citation_text: str
    inputs_used: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ContributionSplit:
    """Distribución exacta del aporte obligatorio (arts. 19, 20 y 23)."""

    umbral_smmlv: float
    base_salary_smmlv: float
    capped_salary_smmlv: float
    base_salary_cop: float
    colpensiones_base_smmlv: float
    accai_base_smmlv: float
    colpensiones_pct: float
    accai_pct: float
    total_contribution_rate_pct: float
    solidarity_fund_rate_pct: float
    employer_contribution_cop: float
    worker_contribution_cop: float
    solidarity_contribution_cop: float
    total_monthly_contribution_cop: float
    colpensiones_monthly_cop: float
    accai_monthly_cop: float
    accai_breakdown_cop: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class DispositionImpact:
    """Indica si una de las 9 disposiciones devueltas afecta al afiliado."""

    article: str
    topic: str
    chamber_result: str
    status: str
    risk_note: str
    affects_affiliate: bool
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CalculationResult:
    """Resultado completo, reproducible y auditable de una evaluación."""

    affiliate_id: str
    rule_version: str
    calculation_date: str
    knowledge_date: str
    cutoff_date: str
    regime: str
    regime_label: str
    in_transition: bool
    eligible_for_old_age_pension: bool
    required_age: int | None
    required_weeks: int | None
    effective_weeks_at_cutoff: int
    weeks_missing_for_pension: int
    children_reduction_weeks_potential: int
    estimated_monthly_benefit_cop: float
    estimated_monthly_benefit_smmlv: float
    contribution_split: ContributionSplit
    affected_by_dispositions: list[DispositionImpact]
    has_disposition_risk: bool
    trace: list[RuleEvaluationTrace]
    result_hash: str
    disclaimer: str = "Información general con datos sintéticos, no es asesoría pensional. Reglas derivadas de P18 v0.2 (requieren validación jurídica y actuarial)."
    summary_explanation: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ImpactDiff:
    """Diferencia por afiliado al comparar dos versiones normativas."""

    affiliate_id: str
    name: str
    age: int
    sex: str
    weeks_contributed: int
    salary_smmlv: float
    base_regime: str
    base_regime_label: str
    compare_regime: str
    compare_regime_label: str
    regime_changed: bool
    base_in_transition: bool
    compare_in_transition: bool
    base_benefit_cop: float
    compare_benefit_cop: float
    benefit_delta_cop: float
    base_colpensiones_cop: float
    compare_colpensiones_cop: float
    base_accai_cop: float
    compare_accai_cop: float
    base_disposition_risk: bool
    compare_disposition_risk: bool
    changed: bool
    responsible_rules: list[str]
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SimulationSummary:
    """Resumen agregado de una simulación de impacto normativo."""

    base_version: str
    compare_version: str
    overrides_applied: dict[str, Any]
    total_evaluated: int
    total_changed: int
    regime_transitions_count: int
    transition_entries_base: int
    transition_entries_compare: int
    transition_delta: int
    net_monthly_benefit_delta_cop: float
    affected_by_dispositions_base: int
    affected_by_dispositions_compare: int
    base_regime_distribution: dict[str, int]
    compare_regime_distribution: dict[str, int]
    transition_matrix: dict[str, int]
    responsible_rules_summary: dict[str, int]
    diffs: list[ImpactDiff]
    privacy_note: str = "Demostración sintética: en producción no se exponen grupos menores de 20 personas."

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class VersionRecord:
    """Registro de versión de reglas y estado maker-checker."""

    version_id: str
    label: str
    status: str  # borrador | en_revision | aprobada | rechazada | vigente | simulacion
    effective_date: str
    source_file: str
    description: str
    created_by: str
    created_by_role: str
    created_at: str
    updated_at: str
    reviewed_by: str | None = None
    reviewed_by_role: str | None = None
    reviewed_at: str | None = None
    approvals: list[dict[str, str]] = field(default_factory=list)
    overrides: dict[str, Any] = field(default_factory=dict)
    sha256_fingerprint: str = ""
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class AuditEntry:
    """Entrada inmutable en la bitácora de auditoría."""

    entry_id: str
    timestamp: str
    version_id: str
    action: str  # created | override_updated | submit | approve | reject | revert
    actor: str
    role: str
    from_status: str
    to_status: str
    notes: str
    sha256_fingerprint: str
    entry_hash: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
