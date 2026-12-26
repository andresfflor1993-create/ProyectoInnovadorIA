"""Gestión de versiones, firmas maker-checker y bitácora de auditoría (P18)."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from engine.models import AuditEntry, VersionRecord

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_DIR = REPO_ROOT / "spec"
DEFAULT_AUDIT_PATH = Path(__file__).resolve().parent / "audit_log.json"

ALLOWED_REVIEWER_ROLES = {"juridica", "actuaria", "direccion"}


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def compute_ruleset_fingerprint(source_file: Path, overrides: dict[str, Any] | None = None) -> str:
    """Calcula huella SHA-256 determinística sobre reglas + parámetros sobrescritos."""
    with source_file.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    canonical = json.dumps(
        {
            "ruleset": payload,
            "overrides": overrides or {},
        },
        sort_keys=True,
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def compute_entry_hash(entry_data: dict[str, Any], prev_hash: str = "GENESIS") -> str:
    """Hash encadenado para la bitácora inmutable de auditoría."""
    canonical = json.dumps(
        {"prev": prev_hash, "entry": entry_data},
        sort_keys=True,
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


class VersioningManager:
    """Controla ciclo de vida de versiones y segregación maker-checker."""

    def __init__(self, audit_path: Path | str | None = None) -> None:
        self.audit_path = Path(audit_path) if audit_path else DEFAULT_AUDIT_PATH
        self.versions: dict[str, VersionRecord] = {}
        self.audit_log: list[AuditEntry] = []
        self._load_or_init()

    def _default_versions(self) -> dict[str, VersionRecord]:
        now = _utc_now()
        v1_path = SPEC_DIR / "rules_v1.json"
        v2_path = SPEC_DIR / "rules_v2_sim.json"
        v1_fp = compute_ruleset_fingerprint(v1_path)
        v2_fp = compute_ruleset_fingerprint(v2_path)
        return {
            "v1.0-vigente": VersionRecord(
                version_id="v1.0-vigente",
                label="v1.0 Vigente (Corte 2027-04-01, Umbral 2,3 SMMLV)",
                status="vigente",
                effective_date="2027-04-01",
                source_file="spec/rules_v1.json",
                description=(
                    "Versión base derivada de P18 v0.2 (Ley 2381 de 2024 + Sentencia C-264 de 2026). "
                    "Incluye 28 reglas base y 9 disposiciones devueltas marcadas como pendientes."
                ),
                created_by="sistema_p18",
                created_by_role="actuaria",
                created_at=now,
                updated_at=now,
                reviewed_by="comite_normativo",
                reviewed_by_role="juridica",
                reviewed_at=now,
                approvals=[
                    {"actor": "comite_normativo", "role": "juridica", "at": now},
                    {"actor": "lider_actuaria", "role": "actuaria", "at": now},
                ],
                overrides={},
                sha256_fingerprint=v1_fp,
                notes="Requiere validación jurídica y actuarial formal antes de producción.",
            ),
            "v2.0-simulacion": VersionRecord(
                version_id="v2.0-simulacion",
                label="v2.0 Simulación (Corte 2028-04-01, Umbral 3,0 SMMLV)",
                status="borrador",
                effective_date="2028-04-01",
                source_file="spec/rules_v2_sim.json",
                description=(
                    "Escenario hipotético para análisis de impacto: umbral 3,0 SMMLV, "
                    "corte 2028-04-01 y simulación de firmeza del Art. 36 (reducción por hijos)."
                ),
                created_by="analista_p18",
                created_by_role="actuaria",
                created_at=now,
                updated_at=now,
                overrides={
                    "umbral_smmlv": 3.0,
                    "fecha_corte_reforma": "2028-04-01",
                },
                sha256_fingerprint=v2_fp,
                notes="Borrador de simulación; no apto para canales de afiliados.",
            ),
        }

    def _load_or_init(self) -> None:
        if self.audit_path.exists():
            try:
                with self.audit_path.open("r", encoding="utf-8") as fh:
                    data = json.load(fh)
                self.versions = {
                    k: VersionRecord(**v) for k, v in data.get("versions", {}).items()
                }
                self.audit_log = [AuditEntry(**e) for e in data.get("audit_log", [])]
                if self.versions:
                    return
            except (json.JSONDecodeError, TypeError, KeyError):
                pass

        self.versions = self._default_versions()
        self.audit_log = []
        for rec in self.versions.values():
            self._append_audit(
                version_id=rec.version_id,
                action="created",
                actor=rec.created_by,
                role=rec.created_by_role,
                from_status="nuevo",
                to_status=rec.status,
                notes=f"Inicialización automática de {rec.version_id}.",
                sha256_fingerprint=rec.sha256_fingerprint,
            )
        self._persist()

    def _persist(self) -> None:
        payload = {
            "versions": {k: v.to_dict() for k, v in self.versions.items()},
            "audit_log": [e.to_dict() for e in self.audit_log],
        }
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)
        with self.audit_path.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)

    def _append_audit(
        self,
        version_id: str,
        action: str,
        actor: str,
        role: str,
        from_status: str,
        to_status: str,
        notes: str,
        sha256_fingerprint: str,
    ) -> AuditEntry:
        prev_hash = self.audit_log[-1].entry_hash if self.audit_log else "GENESIS"
        entry_id = f"AUD-{len(self.audit_log) + 1:04d}"
        ts = _utc_now()
        body = {
            "entry_id": entry_id,
            "timestamp": ts,
            "version_id": version_id,
            "action": action,
            "actor": actor,
            "role": role,
            "from_status": from_status,
            "to_status": to_status,
            "notes": notes,
            "sha256_fingerprint": sha256_fingerprint,
        }
        entry_hash = compute_entry_hash(body, prev_hash=prev_hash)
        entry = AuditEntry(**body, entry_hash=entry_hash)
        self.audit_log.append(entry)
        return entry

    def resolve_rules_path(self, version_key: str | None) -> Path:
        key = (version_key or "v1").strip().lower()
        if key in ("v2", "v2.0", "v2.0-simulacion", "sim", "simulacion"):
            return SPEC_DIR / "rules_v2_sim.json"
        return SPEC_DIR / "rules_v1.json"

    def list_versions(self) -> list[dict[str, Any]]:
        return [v.to_dict() for v in self.versions.values()]

    def get_audit_log(self) -> list[dict[str, Any]]:
        return [e.to_dict() for e in reversed(self.audit_log)]

    def update_overrides(
        self,
        version_id: str,
        overrides: dict[str, Any],
        actor: str,
        role: str,
        notes: str = "",
    ) -> VersionRecord:
        if version_id not in self.versions:
            raise KeyError(f"Versión no encontrada: {version_id}")
        rec = self.versions[version_id]
        src = REPO_ROOT / rec.source_file
        rec.overrides = {**rec.overrides, **overrides}
        rec.sha256_fingerprint = compute_ruleset_fingerprint(src, rec.overrides)
        rec.updated_at = _utc_now()
        rec.notes = notes or rec.notes
        self._append_audit(
            version_id=version_id,
            action="override_updated",
            actor=actor,
            role=role,
            from_status=rec.status,
            to_status=rec.status,
            notes=notes or f"Parámetros actualizados: {list(overrides.keys())}",
            sha256_fingerprint=rec.sha256_fingerprint,
        )
        self._persist()
        return rec

    def create_draft_version(
        self,
        label: str,
        description: str,
        overrides: dict[str, Any],
        actor: str = "radar.normativo",
        role: str = "maker",
        base_version: str = "v1",
    ) -> tuple[VersionRecord, AuditEntry]:
        """Crea una nueva versión borrador con overrides personalizados para flujo maker-checker."""
        idx = len(self.versions) + 1
        version_id = f"v2.{idx}-borrador"
        while version_id in self.versions:
            idx += 1
            version_id = f"v2.{idx}-borrador"
        src = self.resolve_rules_path(base_version)
        rel_src = str(src.relative_to(REPO_ROOT))
        fp = compute_ruleset_fingerprint(src, overrides)
        now = _utc_now()
        rec = VersionRecord(
            version_id=version_id,
            label=label.strip() or f"Borrador {version_id}",
            status="borrador",
            effective_date=str(overrides.get("fecha_corte_reforma", "2027-04-01")),
            source_file=rel_src,
            description=description.strip() or "Propuesta generada desde Radar / What-If.",
            created_by=actor.strip() or "maker",
            created_by_role=role.strip().lower() or "maker",
            overrides=dict(overrides),
            sha256_fingerprint=fp,
            notes="Pendiente de revisión jurídica y actuarial.",
            created_at=now,
            updated_at=now,
        )
        self.versions[version_id] = rec
        entry = self._append_audit(
            version_id=version_id,
            action="draft_created",
            actor=rec.created_by,
            role=rec.created_by_role,
            from_status="—",
            to_status="borrador",
            notes=f"Overrides: {list(overrides.keys())}",
            sha256_fingerprint=fp,
        )
        self._persist()
        return rec, entry

    def transition(
        self,
        version_id: str,
        action: str,
        actor: str,
        role: str,
        notes: str = "",
    ) -> tuple[VersionRecord, AuditEntry]:
        """Ejecuta una transición maker-checker (submit | approve | reject)."""
        if version_id not in self.versions:
            raise KeyError(f"Versión no encontrada: {version_id}")

        actor_clean = actor.strip()
        role_clean = role.strip().lower()
        action_clean = action.strip().lower()

        if not actor_clean:
            raise ValueError("El campo 'actor' es obligatorio.")
        if action_clean not in ("submit", "approve", "reject"):
            raise ValueError(f"Acción no válida: '{action}'. Use submit, approve o reject.")

        rec = self.versions[version_id]
        old_status = rec.status
        now = _utc_now()

        if action_clean == "submit":
            if rec.status not in ("borrador", "rechazada"):
                raise ValueError(
                    f"No se puede enviar a revisión una versión en estado '{rec.status}'."
                )
            rec.status = "en_revision"
            rec.created_by = actor_clean
            rec.created_by_role = role_clean
            rec.updated_at = now
            rec.notes = notes or "Enviada a revisión jurídica y actuarial."

        elif action_clean == "approve":
            if role_clean not in ALLOWED_REVIEWER_ROLES:
                raise PermissionError(
                    f"Rol '{role_clean}' no autorizado para aprobar. "
                    f"Roles permitidos: {', '.join(sorted(ALLOWED_REVIEWER_ROLES))}."
                )
            if actor_clean.lower() == rec.created_by.lower():
                raise PermissionError(
                    f"Regla maker-checker violada: '{actor_clean}' propuso esta versión y no puede auto-aprobarla."
                )
            if rec.status not in ("en_revision", "borrador"):
                raise ValueError(
                    f"No se puede aprobar una versión en estado '{rec.status}'."
                )
            rec.status = "aprobada"
            rec.reviewed_by = actor_clean
            rec.reviewed_by_role = role_clean
            rec.reviewed_at = now
            rec.updated_at = now
            rec.approvals.append({"actor": actor_clean, "role": role_clean, "at": now})
            rec.notes = notes or f"Aprobada por {actor_clean} ({role_clean})."

        elif action_clean == "reject":
            if role_clean not in ALLOWED_REVIEWER_ROLES:
                raise PermissionError(
                    f"Rol '{role_clean}' no autorizado para devolver/rechazar. "
                    f"Roles permitidos: {', '.join(sorted(ALLOWED_REVIEWER_ROLES))}."
                )
            if actor_clean.lower() == rec.created_by.lower():
                raise PermissionError(
                    f"Regla maker-checker violada: '{actor_clean}' no puede revisar su propia propuesta."
                )
            rec.status = "rechazada"
            rec.reviewed_by = actor_clean
            rec.reviewed_by_role = role_clean
            rec.reviewed_at = now
            rec.updated_at = now
            rec.notes = notes or f"Devuelta por {actor_clean} ({role_clean})."

        entry = self._append_audit(
            version_id=version_id,
            action=action_clean,
            actor=actor_clean,
            role=role_clean,
            from_status=old_status,
            to_status=rec.status,
            notes=notes or rec.notes,
            sha256_fingerprint=rec.sha256_fingerprint,
        )
        self._persist()
        return rec, entry
