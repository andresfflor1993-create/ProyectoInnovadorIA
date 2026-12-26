"""Servidor HTTP/JSON REST API y archivos estáticos para P18 (Motor Normativo Pensional).

Uso:
    python3 engine/server.py
    PORT=9090 python3 engine/server.py
"""

from __future__ import annotations

import json
import mimetypes
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from engine.advanced import (
    RADAR_SAMPLES,
    analyze_normative_text,
    build_signed_dossier,
    compute_sensitivity,
    parse_and_validate_cohort_csv,
    run_whatif_golden_cases,
    verify_dossier,
)
from engine.rules_engine import RulesEngine
from engine.simulator import load_synthetic_cohort, simulate_impact
from engine.versioning import VersioningManager

SPEC_DIR = REPO_ROOT / "spec"
WEB_DIR = REPO_ROOT / "web"

# Estado compartido del servidor
VERSIONING = VersioningManager()
ENGINE_V1 = RulesEngine(SPEC_DIR / "rules_v1.json", SPEC_DIR / "dispositions.json")
ENGINE_V2 = RulesEngine(SPEC_DIR / "rules_v2_sim.json", SPEC_DIR / "dispositions.json")
CUSTOM_COHORT: dict[str, Any] | None = None


def _active_cohort() -> list[dict[str, Any]]:
    if CUSTOM_COHORT is not None:
        return CUSTOM_COHORT["affiliates"]
    return load_synthetic_cohort()


def _get_engine(version_key: str | None = None, overrides: dict[str, Any] | None = None) -> RulesEngine:
    key = (version_key or "v1").strip().lower()
    base = ENGINE_V2 if key in ("v2", "v2.0", "v2.0-simulacion", "sim", "simulacion") else ENGINE_V1
    if overrides:
        return base.with_overrides(overrides)
    return base


class P18RequestHandler(BaseHTTPRequestHandler):
    """Manejador REST API + estáticos con CORS habilitado."""

    server_version = "P18MotorNormativo/0.2"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        if os.environ.get("P18_QUIET") != "1":
            super().log_message(format, *args)

    def _set_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._set_cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw) if raw.strip() else {}

    def _serve_static(self, rel_path: str) -> None:
        if rel_path in ("", "/"):
            target = WEB_DIR / "index.html"
        else:
            clean = rel_path.lstrip("/")
            target = (WEB_DIR / clean).resolve()
            # Prevenir path traversal fuera de web/
            if WEB_DIR.resolve() not in target.parents and target != WEB_DIR.resolve():
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Acceso denegado."})
                return

        if not target.exists() or not target.is_file():
            self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Recurso no encontrado: {rel_path}"})
            return

        content_type, _ = mimetypes.guess_type(str(target))
        if not content_type:
            content_type = "application/octet-stream"
        if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
            content_type = f"{content_type}; charset=utf-8"

        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self._set_cors_headers()
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self._set_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        try:
            if path == "/api/health":
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "status": "ok",
                        "service": "P18 - Motor Normativo Pensional",
                        "version": ENGINE_V1.ruleset_version,
                        "rules_count": len(ENGINE_V1.rules),
                        "dispositions_count": len(ENGINE_V1.dispositions),
                        "deterministic_no_llm": True,
                    },
                )
                return

            if path == "/api/rules":
                ver = qs.get("version", ["v1"])[0]
                eng = _get_engine(ver)
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "metadata": eng.metadata,
                        "parameters": eng.parameters,
                        "rules": eng.rules,
                        "dispositions": eng.dispositions,
                    },
                )
                return

            if path == "/api/dispositions":
                self._send_json(HTTPStatus.OK, ENGINE_V1.raw_dispositions)
                return

            if path == "/api/affiliates":
                cohort = load_synthetic_cohort()
                regime_filter = qs.get("regime", [None])[0]
                limit = max(1, min(500, int(qs.get("limit", ["50"])[0])))
                offset = max(0, int(qs.get("offset", ["0"])[0]))

                if regime_filter:
                    filtered = []
                    for aff in cohort:
                        res = ENGINE_V1.evaluate(aff)
                        if res.regime == regime_filter:
                            filtered.append(aff)
                    cohort = filtered

                total = len(cohort)
                page = cohort[offset : offset + limit]
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "total": total,
                        "limit": limit,
                        "offset": offset,
                        "affiliates": page,
                    },
                )
                return

            if path == "/api/golden-cases":
                with (SPEC_DIR / "golden_cases.json").open("r", encoding="utf-8") as fh:
                    data = json.load(fh)
                self._send_json(HTTPStatus.OK, data)
                return

            if path == "/api/versions":
                self._send_json(
                    HTTPStatus.OK,
                    {"versions": VERSIONING.list_versions()},
                )
                return

            if path == "/api/audit":
                self._send_json(
                    HTTPStatus.OK,
                    {"audit_log": VERSIONING.get_audit_log()},
                )
                return

            if path == "/api/radar/samples":
                self._send_json(HTTPStatus.OK, {"samples": RADAR_SAMPLES})
                return

            if path == "/api/cohort/status":
                cohort = _active_cohort()
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "source": "csv" if CUSTOM_COHORT is not None else "synthetic",
                        "count": len(cohort),
                        "alerts_count": CUSTOM_COHORT["alerts_count"] if CUSTOM_COHORT is not None else 0,
                        "alerts": CUSTOM_COHORT["alerts"] if CUSTOM_COHORT is not None else [],
                    },
                )
                return

            if path == "/api/sensitivity":
                qs = parse_qs(parsed.query)
                base_ver = (qs.get("base_version") or ["v1"])[0]
                min_u = float((qs.get("min") or ["1.5"])[0])
                max_u = float((qs.get("max") or ["4.0"])[0])
                step_u = float((qs.get("step") or ["0.25"])[0])
                data = compute_sensitivity(
                    base_engine=_get_engine(base_ver),
                    cohort=_active_cohort(),
                    min_umbral=min_u,
                    max_umbral=max_u,
                    step=step_u,
                )
                self._send_json(HTTPStatus.OK, data)
                return

            if path.startswith("/api/"):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Endpoint no encontrado: {path}"})
                return

            self._serve_static(path)

        except Exception as exc:  # noqa: BLE001
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    def do_POST(self) -> None:  # noqa: N802
        global CUSTOM_COHORT
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()
        except json.JSONDecodeError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"JSON inválido: {exc}"})
            return

        try:
            if path == "/api/evaluate":
                affiliate = body.get("affiliate", body)
                if not isinstance(affiliate, dict):
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Se esperaba un objeto 'affiliate'."})
                    return
                version = body.get("version", "v1")
                overrides = body.get("overrides") or {}
                cutoff_date = body.get("cutoff_date")
                calc_date = body.get("calculation_date")
                know_date = body.get("knowledge_date")

                eng = _get_engine(version, overrides=overrides if isinstance(overrides, dict) else None)
                result = eng.evaluate(
                    affiliate,
                    cutoff_date=cutoff_date,
                    calculation_date=calc_date,
                    knowledge_date=know_date,
                )
                self._send_json(HTTPStatus.OK, result.to_dict())
                return

            if path == "/api/simulate":
                base_ver = body.get("base_version", "v1")
                compare_ver = body.get("compare_version", "v2")
                overrides = body.get("overrides") or {}
                if not isinstance(overrides, dict):
                    overrides = {}

                base_eng = _get_engine(base_ver)
                # Si el usuario envía overrides (ej. umbral_smmlv), se aplican sobre la versión comparada
                compare_eng = _get_engine(compare_ver, overrides=overrides)
                summary = simulate_impact(
                    base_engine=base_eng,
                    compare_engine=compare_eng,
                    cohort=_active_cohort(),
                    overrides_applied=overrides,
                )
                self._send_json(HTTPStatus.OK, summary.to_dict())
                return

            if path == "/api/radar/analyze":
                text = str(body.get("text", ""))
                base_ver = body.get("base_version", "v1")
                analysis = analyze_normative_text(text=text, base_engine=_get_engine(base_ver))
                self._send_json(HTTPStatus.OK, analysis)
                return

            if path == "/api/radar/create-draft":
                overrides = body.get("overrides") or {}
                if not isinstance(overrides, dict) or not overrides:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Se requieren 'overrides' no vacíos para crear el borrador."})
                    return
                label = str(body.get("label", "Borrador desde Radar"))
                desc = str(body.get("description", "Propuesta creada desde análisis normativo."))
                actor = str(body.get("actor", "radar.normativo"))
                role = str(body.get("role", "maker"))
                base_ver = str(body.get("base_version", "v1"))
                rec, entry = VERSIONING.create_draft_version(
                    label=label,
                    description=desc,
                    overrides=overrides,
                    actor=actor,
                    role=role,
                    base_version=base_ver,
                )
                self._send_json(HTTPStatus.OK, {"version": rec.to_dict(), "audit_entry": entry.to_dict()})
                return

            if path == "/api/dossier":
                affiliate = body.get("affiliate", {})
                if not isinstance(affiliate, dict):
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Se esperaba un objeto 'affiliate'."})
                    return
                eng = _get_engine(body.get("version", "v1"), overrides=body.get("overrides") or None)
                dossier = build_signed_dossier(
                    engine=eng,
                    affiliate=affiliate,
                    cutoff_date=body.get("cutoff_date"),
                    calculation_date=body.get("calculation_date"),
                )
                self._send_json(HTTPStatus.OK, dossier)
                return

            if path == "/api/dossier/verify":
                dossier = body.get("dossier", body)
                ver = str(dossier.get("rule_version", "v1")) if isinstance(dossier, dict) else "v1"
                report = verify_dossier(dossier=dossier, engine=_get_engine(ver))
                self._send_json(HTTPStatus.OK, report)
                return

            if path == "/api/whatif":
                overrides = body.get("overrides") or {}
                if not isinstance(overrides, dict):
                    overrides = {}
                base_ver = body.get("base_version", "v1")
                eng = _get_engine(base_ver, overrides=overrides)
                report = run_whatif_golden_cases(engine=eng, overrides=overrides)
                self._send_json(HTTPStatus.OK, report)
                return

            if path == "/api/cohort/upload":
                csv_text = str(body.get("csv", ""))
                parsed_cohort = parse_and_validate_cohort_csv(csv_text)
                CUSTOM_COHORT = parsed_cohort
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "source": "csv",
                        "valid_count": parsed_cohort["valid_count"],
                        "alerts_count": parsed_cohort["alerts_count"],
                        "alerts": parsed_cohort["alerts"],
                    },
                )
                return

            if path == "/api/cohort/reset":
                CUSTOM_COHORT = None
                self._send_json(HTTPStatus.OK, {"source": "synthetic", "count": len(load_synthetic_cohort())})
                return

            if path == "/api/versions/transition":
                version_id = str(body.get("version_id", "")).strip()
                action = str(body.get("action", "")).strip()
                actor = str(body.get("actor", "")).strip()
                role = str(body.get("role", "")).strip()
                notes = str(body.get("notes", "")).strip()

                if not version_id or not action or not actor or not role:
                    self._send_json(
                        HTTPStatus.BAD_REQUEST,
                        {"error": "Campos obligatorios: version_id, action, actor, role."},
                    )
                    return

                rec, entry = VERSIONING.transition(
                    version_id=version_id,
                    action=action,
                    actor=actor,
                    role=role,
                    notes=notes,
                )
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "version": rec.to_dict(),
                        "audit_entry": entry.to_dict(),
                    },
                )
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Endpoint no encontrado: {path}"})

        except KeyError as exc:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
        except PermissionError as exc:
            self._send_json(HTTPStatus.FORBIDDEN, {"error": str(exc)})
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception as exc:  # noqa: BLE001
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})


def create_server(host: str = "0.0.0.0", port: int = 8080) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), P18RequestHandler)


def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    host = os.environ.get("HOST", "0.0.0.0")
    server = create_server(host=host, port=port)
    print(f"P18 Motor Normativo Pensional escuchando en http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
