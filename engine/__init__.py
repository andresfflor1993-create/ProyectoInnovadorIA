"""P18 - Motor Normativo Pensional (ProyectoInnovadorIA).

Motor determinístico, sin IA en los cálculos, con trazabilidad completa
por artículo, control de versiones y flujo maker-checker.
"""

from engine.models import (
    Affiliate,
    AuditEntry,
    CalculationResult,
    ContributionSplit,
    DispositionImpact,
    ImpactDiff,
    Rule,
    RuleEvaluationTrace,
    SimulationSummary,
    VersionRecord,
)

__all__ = [
    "Affiliate",
    "AuditEntry",
    "CalculationResult",
    "ContributionSplit",
    "DispositionImpact",
    "ImpactDiff",
    "Rule",
    "RuleEvaluationTrace",
    "SimulationSummary",
    "VersionRecord",
]
