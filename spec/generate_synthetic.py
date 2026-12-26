#!/usr/bin/env python3
"""Deterministic synthetic data & golden test case generator for P18 Motor Normativo Pensional.

Uses Python standard library only. Fixed seed: 2381 (per P18 v0.2 HU-05).
Generates:
  - spec/affiliates_synthetic.json (250 synthetic affiliates)
  - spec/golden_cases.json (40 explicit golden test cases)

All data is strictly synthetic and fictitious. Derived from docs/P18_SPEC.md (P18 v0.2).
"""

from __future__ import annotations

import datetime as dt
import json
import random
from pathlib import Path
from typing import Any

SEED = 2381
SPEC_DIR = Path(__file__).resolve().parent
REF_DATE = dt.date(2027, 4, 1)
SMMLV_REF_COP = 1_423_500
UVT_REF_COP = 49_799


def _weeks_between(d1: dt.date, d2: dt.date) -> int:
    return int(round((d2 - d1).days / 7.0))


def _make_affiliate(
    aff_id: str,
    sex: str,
    birth_date: str,
    weeks_at_2027: int,
    salary_smmlv: float,
    *,
    children: int = 0,
    in_poverty: bool = False,
    has_bond: bool = False,
    ethnic_rural: bool = False,
    transfer_date: str | None = None,
    double_advisory: bool = False,
    eval_year: int = 2027,
    segment: str = "general",
    label: str | None = None,
    weeks_2025_override: int | None = None,
    weeks_2028_override: int | None = None,
) -> dict[str, Any]:
    bd = dt.date.fromisoformat(birth_date)
    age = REF_DATE.year - bd.year - ((REF_DATE.month, REF_DATE.day) < (bd.month, bd.day))
    w_2025 = weeks_2025_override if weeks_2025_override is not None else max(0, weeks_at_2027 - 91)
    w_2028 = weeks_2028_override if weeks_2028_override is not None else weeks_at_2027 + 52
    has_individual_account = salary_smmlv > 2.3
    # Illustrative annual pension estimate in UVT (strictly for flagging Art. 84 >= 1000 UVT)
    estimated_monthly_cop = min(salary_smmlv, 25.0) * 0.65 * SMMLV_REF_COP
    est_pension_uvt_annual = round((estimated_monthly_cop * 13) / UVT_REF_COP, 2)

    return {
        "id": aff_id,
        "label": label or aff_id,
        "sex": sex,
        "birth_date": birth_date,
        "age": age,
        "children": children,
        "weeks_total": weeks_at_2027,
        "weeks_at_2025_07_01": w_2025,
        "weeks_at_2027_04_01": weeks_at_2027,
        "weeks_at_2028_04_01": w_2028,
        "salary_smmlv": round(float(salary_smmlv), 2),
        "in_poverty_or_vulnerability": in_poverty,
        "has_individual_account": has_individual_account,
        "has_pension_bond": has_bond,
        "ethnic_or_rural_community": ethnic_rural,
        "estimated_pension_uvt_annual": est_pension_uvt_annual,
        "transfer_request_date": transfer_date,
        "double_advisory_completed": double_advisory,
        "evaluation_year": eval_year,
        "segment": segment,
    }


def generate_affiliates(seed: int = SEED, total_count: int = 250) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    affiliates: list[dict[str, Any]] = []

    # 1. Explicit curated edge & spec cases (first 28 affiliates)
    curated = [
        # Rosa from P18 v0.2 Section 5
        _make_affiliate(
            "AF-0001", "F", "1976-07-14", 711, 3.0,
            children=2, eval_year=2033, segment="caso_rosa_seccion_5",
            label="Rosa (caso ficticio P18 v0.2 Secc. 5)",
            weeks_2025_override=620, weeks_2028_override=763,
        ),
        # Transition boundaries for women (749, 750, 751)
        _make_affiliate("AF-0002", "F", "1975-03-10", 749, 2.3, children=1, segment="borde_transicion_mujer", label="Mujer borde 749 sem"),
        _make_affiliate("AF-0003", "F", "1975-03-10", 750, 2.3, children=1, segment="borde_transicion_mujer", label="Mujer borde 750 sem"),
        _make_affiliate("AF-0004", "F", "1975-03-10", 751, 3.5, children=2, segment="borde_transicion_mujer", label="Mujer borde 751 sem"),
        # Transition boundaries for men (899, 900, 901)
        _make_affiliate("AF-0005", "M", "1972-06-20", 899, 4.0, segment="borde_transicion_hombre", label="Hombre borde 899 sem"),
        _make_affiliate("AF-0006", "M", "1972-06-20", 900, 4.0, segment="borde_transicion_hombre", label="Hombre borde 900 sem"),
        _make_affiliate("AF-0007", "M", "1972-06-20", 901, 5.0, segment="borde_transicion_hombre", label="Hombre borde 901 sem"),
        # Salary threshold boundaries (2.3, 2.31, 3.0, 4.0, 7.0, 11.0, 19.0, 20.0, 25.0, 30.0)
        _make_affiliate("AF-0008", "M", "1985-04-01", 400, 1.0, segment="borde_salario", label="Salario 1.0 SMMLV"),
        _make_affiliate("AF-0009", "F", "1985-04-01", 400, 2.3, segment="borde_salario", label="Salario exacto 2.3 SMMLV"),
        _make_affiliate("AF-0010", "F", "1985-04-01", 400, 2.31, segment="borde_salario", label="Salario 2.31 SMMLV"),
        _make_affiliate("AF-0011", "M", "1984-09-12", 520, 3.0, segment="borde_salario", label="Salario 3.0 SMMLV (CP-05/CP-25)"),
        _make_affiliate("AF-0012", "M", "1982-01-15", 600, 4.0, segment="borde_salario", label="Salario 4.0 SMMLV (aporte solidario)"),
        _make_affiliate("AF-0013", "F", "1980-08-30", 650, 7.0, children=2, segment="borde_salario", label="Salario 7.0 SMMLV"),
        _make_affiliate("AF-0014", "M", "1979-11-05", 700, 11.0, segment="borde_salario", label="Salario 11.0 SMMLV"),
        _make_affiliate("AF-0015", "M", "1978-05-22", 780, 19.0, segment="borde_salario", label="Salario 19.0 SMMLV (ambigüedad solidario)"),
        _make_affiliate("AF-0016", "F", "1978-02-18", 680, 20.0, children=1, segment="borde_salario", label="Salario 20.0 SMMLV"),
        _make_affiliate("AF-0017", "M", "1977-07-07", 800, 25.0, segment="borde_salario", label="Salario tope 25.0 SMMLV"),
        _make_affiliate("AF-0018", "M", "1977-07-07", 800, 30.0, has_bond=True, segment="borde_salario", label="Salario 30.0 SMMLV (supera tope)"),
        # Solidario cases
        _make_affiliate("AF-0019", "F", "1964-03-01", 120, 0.5, in_poverty=True, segment="pilar_solidario", label="Mujer 63a pobreza solidario"),
        _make_affiliate("AF-0020", "M", "1960-01-10", 80, 0.5, in_poverty=True, ethnic_rural=True, segment="pilar_solidario", label="Hombre 67a pobreza étnico"),
        # Semicontributivo cases
        _make_affiliate("AF-0021", "F", "1966-05-15", 300, 1.0, segment="pilar_semicontributivo", label="Mujer 60a 300 sem"),
        _make_affiliate("AF-0022", "F", "1965-02-20", 650, 1.2, children=3, segment="pilar_semicontributivo", label="Mujer 62a 650 sem"),
        _make_affiliate("AF-0023", "M", "1961-04-01", 999, 1.5, segment="pilar_semicontributivo", label="Hombre 66a 999 sem"),
        _make_affiliate("AF-0024", "M", "1961-04-01", 299, 1.0, in_poverty=True, segment="borde_semicontributivo", label="Hombre 66a 299 sem"),
        # Transfer window CP-26 cases
        _make_affiliate("AF-0025", "F", "1974-01-15", 780, 3.0, transfer_date="2026-07-16", double_advisory=True, segment="traslado_cp26", label="Traslado en cierre 2026-07-16"),
        _make_affiliate("AF-0026", "F", "1974-01-15", 780, 3.0, transfer_date="2026-07-17", double_advisory=True, segment="traslado_cp26", label="Traslado post-cierre 2026-07-17"),
        # Leap year birthday (P03) & disposition flags
        _make_affiliate("AF-0027", "F", "1980-02-29", 720, 2.8, children=3, ethnic_rural=True, has_bond=True, eval_year=2036, segment="especiales_p03", label="Bisiesto 29-feb + 3 hijos + étnico + bono"),
        _make_affiliate("AF-0028", "M", "1968-12-01", 1050, 12.0, has_bond=True, segment="especiales_p03", label="Hombre transición con bono + Art 84 UVT"),
    ]
    affiliates.extend(curated)

    salary_pool = [
        1.0, 1.2, 1.5, 1.8, 2.0, 2.29, 2.3, 2.31, 2.5, 2.8, 3.0,
        3.5, 4.0, 5.0, 6.5, 7.0, 9.0, 11.0, 15.0, 19.0, 20.0, 22.0, 25.0, 28.0,
    ]

    for idx in range(len(curated) + 1, total_count + 1):
        aff_id = f"AF-{idx:04d}"
        sex = rng.choice(["F", "M"])
        profile = rng.choices(
            ["solidario", "semicontributivo", "prima_media", "ahorro_comp", "transicion", "border_flip"],
            weights=[10, 14, 24, 24, 16, 12],
            k=1,
        )[0]

        children = rng.choices([0, 1, 2, 3, 4], weights=[30, 25, 25, 15, 5], k=1)[0] if sex == "F" else 0
        ethnic_rural = rng.random() < 0.14
        has_bond = False
        in_poverty = False
        eval_year = rng.randint(2027, 2036)
        transfer_date = None
        double_advisory = False

        if profile == "solidario":
            birth_year = rng.randint(1950, 1966 if sex == "F" else 1961)
            weeks_2027 = rng.randint(0, 290)
            salary = round(rng.uniform(0.5, 1.2), 2)
            in_poverty = True
        elif profile == "semicontributivo":
            birth_year = rng.randint(1955, 1966 if sex == "F" else 1961)
            weeks_2027 = rng.randint(300, 990)
            salary = round(rng.uniform(1.0, 2.2), 2)
            in_poverty = rng.random() < 0.25
        elif profile == "prima_media":
            birth_year = rng.randint(1975, 2002)
            weeks_2027 = rng.randint(50, 720 if sex == "F" else 860)
            salary = rng.choice([1.0, 1.2, 1.5, 1.8, 2.0, 2.25, 2.3])
        elif profile == "ahorro_comp":
            birth_year = rng.randint(1975, 1998)
            weeks_2027 = rng.randint(120, 730 if sex == "F" else 880)
            salary = rng.choice([s for s in salary_pool if s > 2.3])
            has_bond = rng.random() < 0.15
        elif profile == "transicion":
            birth_year = rng.randint(1963, 1978)
            weeks_2027 = rng.randint(750, 1450) if sex == "F" else rng.randint(900, 1550)
            salary = rng.choice(salary_pool)
            has_bond = rng.random() < 0.35
            if rng.random() < 0.2:
                transfer_date = rng.choice(["2026-06-15", "2026-07-16", "2026-07-17", "2026-08-01"])
                double_advisory = rng.random() < 0.75
        else:  # border_flip: flips between v1 (2027-04-01) and v2 (2028-04-01) or threshold 2.3 vs 3.0
            birth_year = rng.randint(1972, 1984)
            if sex == "F":
                weeks_2027 = rng.randint(700, 755)
            else:
                weeks_2027 = rng.randint(850, 905)
            salary = rng.choice([2.3, 2.4, 2.6, 2.8, 3.0, 3.2, 4.0])
            has_bond = rng.random() < 0.2

        birth_month = rng.randint(1, 12)
        birth_day = rng.randint(1, 28)
        birth_date = f"{birth_year:04d}-{birth_month:02d}-{birth_day:02d}"

        affiliates.append(
            _make_affiliate(
                aff_id,
                sex,
                birth_date,
                weeks_2027,
                salary,
                children=children,
                in_poverty=in_poverty,
                has_bond=has_bond,
                ethnic_rural=ethnic_rural,
                transfer_date=transfer_date,
                double_advisory=double_advisory,
                eval_year=eval_year,
                segment=profile,
            )
        )

    return affiliates


def generate_golden_cases() -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []

    def add(
        gc_id: str,
        description: str,
        category: str,
        affiliate: dict[str, Any],
        expected_regime: str,
        expected_rules_applied: list[str],
        notes: str,
        *,
        cutoff_date: str = "2027-04-01",
        expected_values: dict[str, Any] | None = None,
    ) -> None:
        cases.append(
            {
                "id": gc_id,
                "description": description,
                "category": category,
                "reference_cutoff_date": cutoff_date,
                "affiliate": affiliate,
                "expected_regime": expected_regime,
                "expected_rules_applied": expected_rules_applied,
                "expected_values": expected_values or {},
                "notes": notes,
                "signed_by_actuary": False,
                "signature_status": "pendiente_firma_actuaria_p18",
                "source_document": "docs/P18_SPEC.md (P18 v0.2 - requiere revisión jurídica)",
            }
        )

    # Rosa Section 5 scenarios (CP-04 & CP-09)
    rosa_base = _make_affiliate(
        "GC-ROSA", "F", "1976-07-14", 711, 3.0,
        children=2, eval_year=2033, segment="caso_rosa",
        label="Rosa (P18 v0.2 Secc. 5)",
        weeks_2025_override=620, weeks_2028_override=763,
    )
    add(
        "GC-001", "Caso Rosa - corte original 2025-07-01 (620 semanas, no transición)",
        "caso_rosa_fechas", {**rosa_base, "weeks_total": 620},
        "pilar_contributivo_ahorro_complementario",
        ["R-094-ORIG", "R-075", "R-019", "R-020", "R-023-C", "R-023-D", "R-023-E", "R-023-F"],
        "P18 v0.2 Secc. 5: 620 < 750 semanas en 2025-07-01 -> Ley 2381.",
        cutoff_date="2025-07-01",
        expected_values={"in_transition": False, "weeks_at_cutoff": 620, "prima_media_smmlv": 2.3, "ahorro_individual_smmlv": 0.7},
    )
    add(
        "GC-002", "Caso Rosa - corte vigente 2027-04-01 (711 semanas, faltan 39)",
        "caso_rosa_fechas", {**rosa_base, "weeks_total": 711},
        "pilar_contributivo_ahorro_complementario",
        ["R-094", "R-075", "R-019", "R-020", "R-032-SEM-M", "R-036-D"],
        "P18 v0.2 Secc. 5 / CP-04: 711 < 750 semanas en 2027-04-01 -> Ley 2381. En 2033 exige 1.075 semanas (sin Art. 36).",
        cutoff_date="2027-04-01",
        expected_values={"in_transition": False, "weeks_at_cutoff": 711, "required_weeks_vejez_2033": 1075},
    )
    add(
        "GC-003", "Caso Rosa - escenario hipotético 2028-04-01 (763 semanas, transición)",
        "caso_rosa_fechas", {**rosa_base, "weeks_total": 763},
        "regimen_transicion",
        ["R-075", "R-075-M", "R-032-L100"],
        "P18 v0.2 Secc. 5 / CP-04: 763 >= 750 semanas en 2028-04-01 -> Régimen de transición (Ley 100).",
        cutoff_date="2028-04-01",
        expected_values={"in_transition": True, "weeks_at_cutoff": 763},
    )
    add(
        "GC-004", "Caso Rosa - simulación Art. 36 lectura A (2 hijos, 2033 -> 975 semanas)",
        "simulacion_art36", {**rosa_base, "weeks_total": 711, "evaluation_year": 2033},
        "pilar_contributivo_ahorro_complementario",
        ["R-032-SEM-M", "R-036-D"],
        "CP-09: Art. 36 en estado pendiente/simulación. 1.075 - (2 * 50) = 975 semanas (adelanta 171 días).",
        expected_values={"simulated_required_weeks_with_children": 975, "is_simulation": True},
    )

    # CP-01, CP-02, CP-03 Transition boundary cases
    add(
        "GC-005", "CP-01: Mujer con 749 semanas en la fecha de corte",
        "borde_transicion", _make_affiliate("GC-AF05", "F", "1975-05-01", 749, 2.3),
        "pilar_contributivo_prima_media", ["R-094", "R-075", "R-019-EXACTO", "R-020"],
        "Una semana por debajo del umbral de transición (750) -> Ley 2381.",
        expected_values={"in_transition": False},
    )
    add(
        "GC-006", "CP-02: Mujer con 750 semanas exactas en la fecha de corte",
        "borde_transicion", _make_affiliate("GC-AF06", "F", "1975-05-01", 750, 2.3),
        "regimen_transicion", ["R-094", "R-075", "R-075-M", "R-032-L100"],
        "Cumple exactamente 750 semanas -> Régimen de transición (Ley 100).",
        expected_values={"in_transition": True},
    )
    add(
        "GC-007", "Mujer con 751 semanas en la fecha de corte",
        "borde_transicion", _make_affiliate("GC-AF07", "F", "1975-05-01", 751, 3.0),
        "regimen_transicion", ["R-094", "R-075", "R-075-M", "R-032-L100"],
        "Supera el umbral de 750 semanas -> Régimen de transición.",
        expected_values={"in_transition": True},
    )
    add(
        "GC-008", "CP-03a: Hombre con 899 semanas en la fecha de corte",
        "borde_transicion", _make_affiliate("GC-AF08", "M", "1972-04-01", 899, 4.0),
        "pilar_contributivo_ahorro_complementario", ["R-094", "R-075", "R-019", "R-020", "R-020-SOL-MIN"],
        "Una semana por debajo del umbral de transición (900) -> Ley 2381.",
        expected_values={"in_transition": False},
    )
    add(
        "GC-009", "CP-03b: Hombre con 900 semanas exactas en la fecha de corte",
        "borde_transicion", _make_affiliate("GC-AF09", "M", "1972-04-01", 900, 4.0),
        "regimen_transicion", ["R-094", "R-075", "R-075-H", "R-032-L100"],
        "Cumple exactamente 900 semanas -> Régimen de transición (Ley 100).",
        expected_values={"in_transition": True},
    )
    add(
        "GC-010", "Hombre con 901 semanas en la fecha de corte",
        "borde_transicion", _make_affiliate("GC-AF10", "M", "1972-04-01", 901, 2.0),
        "regimen_transicion", ["R-094", "R-075", "R-075-H", "R-032-L100"],
        "Supera el umbral de 900 semanas -> Régimen de transición.",
        expected_values={"in_transition": True},
    )

    # CP-05, CP-06, CP-07, CP-25 Salary split & contribution cases
    add(
        "GC-011", "CP-05: Ingreso base de 3 SMMLV (2,3 prima media / 0,7 ahorro / 0,48 aporte)",
        "calculo_cotizacion", _make_affiliate("GC-AF11", "M", "1986-01-10", 400, 3.0),
        "pilar_contributivo_ahorro_complementario",
        ["R-019", "R-020", "R-023-C", "R-023-D", "R-023-E", "R-023-F"],
        "CP-05 y CP-25: 3,0 * 0,16 = 0,48 SMMLV total.",
        expected_values={
            "prima_media_smmlv": 2.3, "ahorro_individual_smmlv": 0.7,
            "total_contribution_smmlv": 0.48,
            "dist_cuenta_individual_smmlv": 0.0924,
            "dist_fondo_ahorro_smmlv": 0.007,
            "dist_admin_smmlv": 0.0056,
            "dist_seguros_smmlv": 0.007,
        },
    )
    add(
        "GC-012", "CP-06: Ingreso base exacto de 2,3 SMMLV (0 a ahorro individual)",
        "borde_salario", _make_affiliate("GC-AF12", "F", "1990-06-15", 300, 2.3),
        "pilar_contributivo_prima_media", ["R-019-EXACTO", "R-020"],
        "Todo el ingreso base va a prima media; 0 a ahorro individual.",
        expected_values={"prima_media_smmlv": 2.3, "ahorro_individual_smmlv": 0.0, "total_contribution_smmlv": 0.368},
    )
    add(
        "GC-013", "Ingreso base de 2,31 SMMLV (activa ahorro individual por 0,01 SMMLV)",
        "borde_salario", _make_affiliate("GC-AF13", "F", "1990-06-15", 300, 2.31),
        "pilar_contributivo_ahorro_complementario", ["R-019", "R-020", "R-023-C", "R-023-D", "R-023-E", "R-023-F"],
        "Un centésimo por encima de 2,3 SMMLV activa distribución del art. 23.",
        expected_values={"prima_media_smmlv": 2.3, "ahorro_individual_smmlv": 0.01},
    )
    add(
        "GC-014", "CP-07: Ingreso base de 30 SMMLV (aplica tope de 25 SMMLV)",
        "borde_salario", _make_affiliate("GC-AF14", "M", "1980-03-01", 600, 30.0),
        "pilar_contributivo_ahorro_complementario", ["R-019-TOPE", "R-019", "R-020", "R-020-SOL-MAX", "R-084-D"],
        "Tope máximo en 25 SMMLV (2,3 prima media + 22,7 ahorro individual).",
        expected_values={"ibc_effective_smmlv": 25.0, "prima_media_smmlv": 2.3, "ahorro_individual_smmlv": 22.7, "tope_applied": True},
    )
    add(
        "GC-015", "Ingreso base exacto de 25 SMMLV (en el tope, sin recorte)",
        "borde_salario", _make_affiliate("GC-AF15", "M", "1981-03-01", 600, 25.0),
        "pilar_contributivo_ahorro_complementario", ["R-019", "R-020", "R-020-SOL-MAX"],
        "Exactamente 25 SMMLV; aporte total 4,0 SMMLV.",
        expected_values={"ibc_effective_smmlv": 25.0, "total_contribution_smmlv": 4.0},
    )
    add(
        "GC-016", "Ingreso base de 1,0 SMMLV (salario mínimo)",
        "calculo_cotizacion", _make_affiliate("GC-AF16", "F", "1995-08-20", 180, 1.0),
        "pilar_contributivo_prima_media", ["R-019-EXACTO", "R-020"],
        "Aporte obligatorio 0,16 SMMLV (0,12 empleador + 0,04 trabajador).",
        expected_values={"total_contribution_smmlv": 0.16, "employer_smmlv": 0.12, "worker_smmlv": 0.04},
    )
    add(
        "GC-017", "Ingreso base de 4,0 SMMLV (activa aporte solidario mínimo 1,5%)",
        "aporte_solidario", _make_affiliate("GC-AF17", "M", "1987-02-11", 450, 4.0),
        "pilar_contributivo_ahorro_complementario", ["R-019", "R-020", "R-020-SOL-MIN"],
        "Art. 20: aporte solidario adicional desde 4 SMMLV.",
        expected_values={"solidario_rate_applied": 0.015},
    )
    add(
        "GC-018", "Ingreso base de 19,0 SMMLV (zona de ambigüedad tramo solidario)",
        "aporte_solidario", _make_affiliate("GC-AF18", "M", "1983-10-10", 500, 19.0),
        "pilar_contributivo_ahorro_complementario", ["R-019", "R-020", "R-020-SOL-MAX"],
        "P18 v0.2 Secc. 2: límite cercano a 19 SMMLV requiere validación jurídica.",
        expected_values={"alerta_tramo_solidario_19": True},
    )

    # CP-08 Women progressive weeks table (2025..2036)
    for idx, (yr, req_w) in enumerate([(2025, 1275), (2027, 1225), (2033, 1075), (2034, 1050), (2036, 1000)], start=19):
        add(
            f"GC-{idx:03d}", f"CP-08: Semanas exigidas a mujer en {yr} ({req_w} semanas)",
            "tabla_semanas_mujer", _make_affiliate(f"GC-AF{idx:02d}", "F", "1976-04-01", 600, 2.0, eval_year=yr),
            "pilar_contributivo_prima_media", ["R-032-EDAD", "R-032-SEM-M"],
            f"Art. 32 tabla anual progresiva: año {yr} exige {req_w} semanas.",
            expected_values={"required_weeks_vejez": req_w},
        )

    # Solidario cases
    add(
        "GC-024", "Pilar solidario: mujer 63 años en pobreza con 120 semanas",
        "pilar_solidario", _make_affiliate("GC-AF24", "F", "1964-01-01", 120, 0.5, in_poverty=True),
        "pilar_solidario", ["R-017", "R-017-EDAD"],
        "Cumple edad (60+), pobreza/vulnerabilidad y menos de 300 semanas.",
    )
    add(
        "GC-025", "Pilar solidario: hombre 67 años en pobreza con 80 semanas",
        "pilar_solidario", _make_affiliate("GC-AF25", "M", "1960-01-01", 80, 0.5, in_poverty=True),
        "pilar_solidario", ["R-017", "R-017-EDAD"],
        "Cumple edad (65+), pobreza/vulnerabilidad y menos de 300 semanas.",
    )
    add(
        "GC-026", "Borde pilar solidario: mujer 59 años en pobreza (no alcanza edad 60)",
        "pilar_solidario", _make_affiliate("GC-AF26", "F", "1968-01-01", 100, 0.5, in_poverty=True),
        "pilar_contributivo_prima_media", ["R-017-EDAD", "R-019-EXACTO"],
        "Con 59 años aún no alcanza la edad de referencia de 60 años para pilar solidario.",
    )
    add(
        "GC-027", "Borde pilar solidario: hombre 64 años en pobreza (no alcanza edad 65)",
        "pilar_solidario", _make_affiliate("GC-AF27", "M", "1963-01-01", 100, 0.5, in_poverty=True),
        "pilar_contributivo_prima_media", ["R-017-EDAD", "R-019-EXACTO"],
        "Con 64 años aún no alcanza la edad de referencia de 65 años para pilar solidario.",
    )

    # Semicontributivo cases
    add(
        "GC-028", "Pilar semicontributivo: mujer 60 años con 300 semanas exactas",
        "pilar_semicontributivo", _make_affiliate("GC-AF28", "F", "1967-03-01", 300, 1.0),
        "pilar_semicontributivo", ["R-018", "R-018-M"],
        "Borde inferior exacto (60 años, 300 semanas).",
    )
    add(
        "GC-029", "Pilar semicontributivo: mujer 62 años con 650 semanas",
        "pilar_semicontributivo", _make_affiliate("GC-AF29", "F", "1965-03-01", 650, 1.2),
        "pilar_semicontributivo", ["R-018", "R-018-M"],
        "Dentro del rango 300 a 999 semanas y edad >= 60.",
    )
    add(
        "GC-030", "Pilar semicontributivo: hombre 65 años con 999 semanas",
        "pilar_semicontributivo", _make_affiliate("GC-AF30", "M", "1962-03-01", 999, 1.5),
        "pilar_semicontributivo", ["R-018", "R-018-H"],
        "Borde superior exacto antes de 1.000 semanas (en transición si >= 900).",
        expected_values={"note_overlap": "En transición real con >=900 semanas prima R-075; ver caso de 500 semanas."},
    )
    add(
        "GC-031", "Pilar semicontributivo: hombre 66 años con 500 semanas (sin transición)",
        "pilar_semicontributivo", _make_affiliate("GC-AF31", "M", "1961-01-01", 500, 1.2),
        "pilar_semicontributivo", ["R-018", "R-018-H"],
        "500 semanas < 900 (no transición) y 300 <= 500 < 1000 con 66 años -> semicontributivo.",
    )
    add(
        "GC-032", "Borde semicontributivo: hombre 66 años con 299 semanas y pobreza",
        "pilar_semicontributivo", _make_affiliate("GC-AF32", "M", "1961-01-01", 299, 0.8, in_poverty=True),
        "pilar_solidario", ["R-017", "R-017-EDAD"],
        "Con 299 semanas no entra a semicontributivo; en pobreza pasa a pilar solidario.",
    )

    # CP-26 Transfer window historical cases
    add(
        "GC-033", "CP-26a: Solicitud de traslado el 2026-07-16 (último día válido)",
        "traslado_historico",
        _make_affiliate("GC-AF33", "F", "1974-01-15", 780, 3.0, transfer_date="2026-07-16", double_advisory=True),
        "regimen_transicion", ["R-075", "R-076"],
        "CP-26: radicada el 16 de julio de 2026 se evalúa con el artículo 76.",
        expected_values={"eligible_historical_transfer": True},
    )
    add(
        "GC-034", "CP-26b: Solicitud de traslado el 2026-07-17 (ventana cerrada)",
        "traslado_historico",
        _make_affiliate("GC-AF34", "F", "1974-01-15", 780, 3.0, transfer_date="2026-07-17", double_advisory=True),
        "regimen_transicion", ["R-075", "R-076-POST"],
        "CP-26: radicada el 17 de julio de 2026 indica que la oportunidad especial cerró.",
        expected_values={"transfer_window_status": "cerrada"},
    )

    # Returned dispositions flag cases (all 9 represented)
    add(
        "GC-035", "Disposición devuelta DISP-02 (Art. 14 bonos pensionales)",
        "disposicion_devuelta", _make_affiliate("GC-AF35", "M", "1975-01-01", 650, 3.0, has_bond=True),
        "pilar_contributivo_ahorro_complementario", ["R-014-D", "R-019"],
        "Marca alerta pendiente_revision_juridica para DISP-02.",
    )
    add(
        "GC-036", "Disposición devuelta DISP-05 (Art. 36 mujer con 3 hijos, tope máximo 150 sem)",
        "disposicion_devuelta", _make_affiliate("GC-AF36", "F", "1982-06-01", 500, 2.5, children=4, eval_year=2036),
        "pilar_contributivo_ahorro_complementario", ["R-032-SEM-M", "R-036-D"],
        "4 hijos se topan en máximo 3 hijos (150 semanas de reducción): 1.000 - 150 = 850 (piso).",
        expected_values={"simulated_required_weeks_with_children": 850},
    )
    add(
        "GC-037", "Disposición devuelta DISP-07 (Art. 84 impuesto pensiones >= 1.000 UVT)",
        "disposicion_devuelta", _make_affiliate("GC-AF37", "M", "1978-05-01", 700, 15.0),
        "pilar_contributivo_ahorro_complementario", ["R-019", "R-084-D"],
        "Pensión proyectada >= 1.000 UVT anuales activa bandera DISP-07.",
    )
    add(
        "GC-038", "Disposición devuelta DISP-09 (Art. 93 comunidades étnicas y campesinado)",
        "disposicion_devuelta", _make_affiliate("GC-AF38", "F", "1970-08-12", 420, 1.5, ethnic_rural=True),
        "pilar_contributivo_prima_media", ["R-019-EXACTO", "R-093-D"],
        "Afiliada étnica/campesina activa bandera DISP-09 pendiente de decisión Corte.",
    )
    add(
        "GC-039", "Disposiciones devueltas DISP-01/03/04/06/08 en cotizante > 2,3 SMMLV",
        "disposicion_devuelta", _make_affiliate("GC-AF39", "M", "1988-09-09", 400, 6.0),
        "pilar_contributivo_ahorro_complementario", ["R-011-D", "R-019K-D", "R-023T-D", "R-063-D", "R-092-D"],
        "Cotizante sobre umbral de 2,3 SMMLV queda marcado con las disposiciones del componente de ahorro y fondo.",
    )
    add(
        "GC-040", "Afiliado joven sin banderas de transición ni disposiciones especiales",
        "general", _make_affiliate("GC-AF40", "M", "2002-11-20", 60, 1.8),
        "pilar_contributivo_prima_media", ["R-003", "R-094", "R-019-EXACTO", "R-020"],
        "Caso base joven en pilar contributivo de prima media.",
    )

    return cases


def main() -> None:
    affiliates = generate_affiliates(seed=SEED, total_count=250)
    golden_cases = generate_golden_cases()

    aff_path = SPEC_DIR / "affiliates_synthetic.json"
    gc_path = SPEC_DIR / "golden_cases.json"

    aff_payload = {
        "metadata": {
            "seed": SEED,
            "count": len(affiliates),
            "reference_date": REF_DATE.isoformat(),
            "synthetic": True,
            "disclaimer": "Datos 100% sintéticos e inventados para pruebas del motor P18. No corresponden a afiliados reales de Porvenir.",
        },
        "affiliates": affiliates,
    }
    gc_payload = {
        "metadata": {
            "seed": SEED,
            "count": len(golden_cases),
            "signature_status": "pendiente_firma_actuaria_p18",
            "disclaimer": "Casos dorados preliminares derivados de P18 v0.2 (requiere revisión jurídica y firma manual de actuaría según HU-04).",
        },
        "golden_cases": golden_cases,
    }

    aff_path.write_text(json.dumps(aff_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    gc_path.write_text(json.dumps(gc_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Generated {aff_path} ({len(affiliates)} affiliates)")
    print(f"Generated {gc_path} ({len(golden_cases)} golden cases)")


if __name__ == "__main__":
    main()
