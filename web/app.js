/* ============================================================================
   P18 · Motor Normativo Pensional — Prototipo 4 (Mesa de Control Visual)
   Diagrama interactivo de flujo con conectores SVG bezier + scrubber temporal
   ============================================================================ */

(() => {
  "use strict";

  const state = {
    rules: [],
    dispositions: [],
    goldenCases: [],
    versions: [],
    auditLog: [],
    currentEval: null,
    lastSimulation: null,
    activePresetId: "GC-001",
    cutoff: "2027-04-01",
    showAllDiffs: false,
  };

  const $ = (id) => document.getElementById(id);

  /* -------------------- Utilidades -------------------- */

  function esc(val) {
    if (val === null || val === undefined) return "";
    return String(val)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function cop(n) {
    if (n === null || n === undefined || Number.isNaN(Number(n))) return "—";
    return new Intl.NumberFormat("es-CO", {
      style: "currency",
      currency: "COP",
      maximumFractionDigits: 0,
    }).format(Number(n));
  }

  function num(n, dec = 0) {
    if (n === null || n === undefined || Number.isNaN(Number(n))) return "—";
    return new Intl.NumberFormat("es-CO", {
      minimumFractionDigits: dec,
      maximumFractionDigits: dec,
    }).format(Number(n));
  }

  function cleanArticle(raw) {
    if (!raw) return "—";
    return String(raw).trim().replace(/^Art\.\s+(Ley\s+)/i, "$1").replace(/^Art\.\s+(Art\.)/i, "$1");
  }

  function normalizePillar(p) {
    if (!p) return "General";
    const key = String(p).toLowerCase().trim();
    const map = {
      vigencia: "Vigencia",
      transicion: "Transición",
      transición: "Transición",
      cotizacion: "Cotización",
      cotización: "Cotización",
      pilar_solidario: "Pilar Solidario",
      "pilar solidario": "Pilar Solidario",
      pilar_semicontributivo: "Semicontributivo",
      "pilar semicontributivo": "Semicontributivo",
      pilar_contributivo: "Contributivo",
      "pilar contributivo": "Contributivo",
      contributivo: "Contributivo",
      fondo_ahorro: "Fondo de Ahorro",
      pension_vejez: "Pensión de Vejez",
      disposicion_devuelta: "Disposición Devuelta",
      general: "General",
    };
    if (map[key]) return map[key];
    const clean = key.replace(/_/g, " ");
    return clean.charAt(0).toUpperCase() + clean.slice(1);
  }

  function statusChip(status) {
    const s = String(status || "").toLowerCase();
    if (s === "vigente" || s === "aprobada") return `<span class="chip chip-green">Vigente</span>`;
    if (s === "devuelta") return `<span class="chip chip-coral">Devuelta</span>`;
    if (s.includes("revision")) return `<span class="chip chip-amber">En revisión</span>`;
    if (s === "rechazada") return `<span class="chip chip-coral">Rechazada</span>`;
    if (s === "borrador") return `<span class="chip chip-neutral">Borrador</span>`;
    const lbl = status ? String(status).charAt(0).toUpperCase() + String(status).slice(1) : "Borrador";
    return `<span class="chip chip-neutral">${esc(lbl)}</span>`;
  }

  const ACCAI_LABELS = {
    cuenta_individual_13_2: "Cuenta indiv. (13,2%)",
    fondo_ahorro_1_0: "Fondo ahorro (1,0%)",
    administracion_max_0_8: "Admin. máx. (0,8%)",
    seguros_invalidez_muerte_max_1_0: "Seguros máx. (1,0%)",
  };

  const REGIME_SHORT = {
    pilar_contributivo_ahorro_complementario: "Ahorro Compl. (ACCAI)",
    pilar_contributivo_prima_media: "Prima Media",
    regimen_transicion: "Transición (Ley 100)",
    pilar_solidario: "Pilar Solidario",
    pilar_semicontributivo: "Semicontributivo",
  };

  async function api(path, opts = {}) {
    const headers = { ...(opts.headers || {}) };
    if (opts.body && !headers["Content-Type"]) {
      headers["Content-Type"] = "application/json";
    }
    const res = await fetch(path, { ...opts, headers });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const err = new Error(data.error || data.message || `HTTP ${res.status}`);
      err.status = res.status;
      throw err;
    }
    return data;
  }

  /* -------------------- Navegación rail -------------------- */

  const CRUMBS = {
    flujo: "Simulaciones / Flujo de transición",
    cohorte: "Análisis / Impacto en cohorte (250 afiliados)",
    reglas: "Repositorio / 37 reglas ejecutables",
    riesgo: "Sentencia C-264 / 9 disposiciones devueltas",
    aprobaciones: "Gobierno / Maker-checker y auditoría",
  };

  function switchView(name) {
    document.querySelectorAll(".rail-item").forEach((b) => {
      const act = b.dataset.view === name;
      b.classList.toggle("active", act);
      b.setAttribute("aria-selected", act ? "true" : "false");
    });
    document.querySelectorAll(".view").forEach((s) => {
      s.hidden = s.id !== `view-${name}`;
    });
    $("topbar-crumb").textContent = CRUMBS[name] || "";
    if (name === "flujo") requestAnimationFrame(drawWires);
    if (name === "cohorte" && !state.lastSimulation) runSimulation();
    if (name === "aprobaciones") loadAuditAndVersions();
  }

  /* -------------------- Conectores SVG bezier -------------------- */

  function drawWires() {
    const container = $("flow-diagram-inner");
    const svg = $("flow-wires");
    if (!container || !svg || $("view-flujo").hidden) return;

    const crect = container.getBoundingClientRect();
    if (crect.width < 100 || crect.height < 100) return;
    svg.setAttribute("viewBox", `0 0 ${crect.width} ${crect.height}`);

    const getPt = (id, side) => {
      const el = $(id);
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return {
        x: side === "right" ? r.right - crect.left : r.left - crect.left,
        y: r.top + r.height / 2 - crect.top,
      };
    };

    const pIn = getPt("node-input", "right");
    const pColpIn = getPt("node-colp", "left");
    const pColpOut = getPt("node-colp", "right");
    const pAccaiIn = getPt("node-accai", "left");
    const pAccaiOut = getPt("node-accai", "right");
    const pPenIn = getPt("node-pension", "left");
    const pPenOut = getPt("node-pension", "right");
    const pBrkIn = getPt("node-breakdown", "left");
    const pBrkOut = getPt("node-breakdown", "right");
    const pAlertIn = getPt("node-alert-btn", "left");

    const curve = (a, b, color, active = true) => {
      if (!a || !b) return "";
      const mx = (a.x + b.x) / 2;
      return `
        <path d="M ${a.x} ${a.y} C ${mx} ${a.y}, ${mx} ${b.y}, ${b.x} ${b.y}"
          fill="none" stroke="${color}" stroke-width="${active ? 2 : 1.5}" stroke-linecap="round"/>
        <circle cx="${a.x}" cy="${a.y}" r="3.5" fill="${color}"/>
        <circle cx="${b.x}" cy="${b.y}" r="3.5" fill="${color}"/>
      `;
    };

    const accaiActive = Number(state.currentEval?.contribution_split?.accai_base_smmlv || 0) > 0;
    svg.innerHTML = [
      curve(pIn, pColpIn, "#2563EB", true),
      curve(pIn, pAccaiIn, accaiActive ? "#6366F1" : "#CBD5E1", accaiActive),
      curve(pColpOut, pPenIn, "#2563EB", true),
      curve(pAccaiOut, pBrkIn, accaiActive ? "#6366F1" : "#CBD5E1", accaiActive),
      curve(pPenOut, pAlertIn, "#94A3B8", false),
      curve(pBrkOut, pAlertIn, "#DC2626", (state.currentEval?.affected_by_dispositions || []).some((d) => d.affects_affiliate !== false)),
    ].join("");
  }

  /* -------------------- Formulario y evaluación -------------------- */

  function getFormAffiliate() {
    const weeks = Number($("sim-weeks").value || 0);
    return {
      id: state.activePresetId || "SIM-CUSTOM",
      label: $("sim-name").value.trim() || "Afiliado",
      age: Number($("sim-age").value || 0),
      sex: $("sim-sex").value,
      children: Number($("sim-children").value || 0),
      weeks_total: weeks,
      weeks_at_2025_07_01: weeks,
      weeks_at_2027_04_01: weeks,
      weeks_at_2028_04_01: weeks,
      salary_smmlv: Number($("sim-salary").value || 0),
      evaluation_year: Number($("sim-year").value || 2027),
      in_poverty_or_vulnerability: $("sim-poverty").checked,
      has_pension_bond: $("sim-bond").checked,
      ethnic_or_rural_community: $("sim-ethnic").checked,
    };
  }

  function applyGoldenCase(gc) {
    if (!gc) return;
    const a = gc.affiliate || {};
    state.activePresetId = gc.id;
    $("sim-name").value = (a.label || gc.id).split(/[·(]/)[0].trim();
    $("sim-age").value = a.age ?? 50;
    $("sim-sex").value = a.sex || "F";
    $("sim-children").value = a.children ?? 0;
    $("sim-weeks").value = a.weeks_total ?? a.weeks_at_2027_04_01 ?? 0;
    $("sim-salary").value = a.salary_smmlv ?? 3.0;
    $("sim-year").value = a.evaluation_year ?? 2027;
    $("sim-poverty").checked = Boolean(a.in_poverty_or_vulnerability);
    $("sim-bond").checked = Boolean(a.has_pension_bond);
    $("sim-ethnic").checked = Boolean(a.ethnic_or_rural_community);
    if (gc.reference_cutoff_date) {
      setCutoffUI(gc.reference_cutoff_date);
    }
    $("sim-preset").value = gc.id;
    $("flow-preset-select").value = gc.id;
  }

  function setCutoffUI(cutoff) {
    state.cutoff = cutoff;
    $("sim-cutoff").value = cutoff;
    const pctMap = { "2025-07-01": 0, "2027-04-01": 50, "2028-04-01": 100 };
    $("scrubber-fill").style.width = `${pctMap[cutoff] ?? 50}%`;
    document.querySelectorAll(".stop-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.cutoff === cutoff);
    });
  }

  async function evaluateCurrent(affOverride = null, cutoffOverride = null) {
    const affiliate = affOverride || getFormAffiliate();
    const version = $("toggle-v2").checked ? "v2" : $("sim-version").value || "v1";
    const cutoff = cutoffOverride || state.cutoff;

    try {
      const res = await api("/api/evaluate", {
        method: "POST",
        body: JSON.stringify({
          version,
          cutoff_date: cutoff,
          calculation_date: cutoff,
          affiliate,
        }),
      });
      state.currentEval = res;
      renderFlow(res, affiliate);
      renderTraceDrawer(res);
    } catch (err) {
      $("node-in-meta").textContent = `Error: ${err.message}`;
    }
  }

  function renderFlow(r, aff) {
    const cs = r.contribution_split || {};
    const name = (aff.label || r.affiliate_id).split(/[·(]/)[0].trim();
    const weeks = Number(r.effective_weeks_at_cutoff ?? aff.weeks_total ?? 0);

    $("topbar-ver-badge").textContent = r.rule_version;
    $("flow-umbral-chip").textContent = `Umbral: ${num(cs.umbral_smmlv, 1)} SMMLV`;
    $("flow-hash-chip").textContent = `SHA-256 ${String(r.result_hash || "").slice(0, 10)}`;

    // Input node
    $("node-in-badge").textContent = r.in_transition ? "Transición" : "Pilar nuevo";
    $("node-in-badge").className = `chip ${r.in_transition ? "chip-green" : "chip-neutral"}`;
    $("node-in-salary").textContent = `${num(cs.base_salary_smmlv, 1)} SMMLV`;
    $("node-in-cop").textContent = `${cop(cs.base_salary_cop)} COP`;
    $("node-in-meta").textContent = `${name} · ${aff.age} años · ${num(weeks)} sem.`;

    // Split nodes
    $("node-colp-smmlv").textContent = `${num(cs.colpensiones_base_smmlv, 2)} SMMLV`;
    $("node-colp-cop").textContent = `${cop(cs.colpensiones_monthly_cop)} / mes`;

    $("node-accai-smmlv").textContent = `${num(cs.accai_base_smmlv, 2)} SMMLV`;
    $("node-accai-cop").textContent = `${cop(cs.accai_monthly_cop)} / mes`;

    // Destination nodes
    $("node-pension-val").textContent = `${cop(r.estimated_monthly_benefit_cop)} / mes`;
    const missing = Math.max(0, Number(r.weeks_missing_for_pension || 0));
    $("node-pension-meta").textContent = missing > 0 ? `Faltan ${num(missing)} de ${num(r.required_weeks)} sem.` : "Meta de semanas cumplida";

    const bd = cs.accai_breakdown_cop || {};
    $("node-breakdown-list").innerHTML = Object.entries(bd)
      .map(([k, v]) => `<div class="mini-kv"><span>${esc(ACCAI_LABELS[k] || k)}</span><strong>${cop(v)}</strong></div>`)
      .join("");

    // Alert node
    const alerts = (r.affected_by_dispositions || []).filter((d) => d.affects_affiliate !== false);
    $("node-regime-title").textContent = r.regime_label;
    $("node-alert-sub").textContent = alerts.length ? `${alerts.length} disposici${alerts.length === 1 ? "ón" : "ones"} devuelta${alerts.length === 1 ? "" : "s"}` : "Sin alertas devueltas";
    $("node-risk-pill").textContent = alerts.length ? `Revisar (${alerts.length})` : "Conforme";
    $("node-risk-pill").className = alerts.length ? "risk-pill" : "chip chip-green";

    // Trace count
    const seen = new Set();
    const dedup = (r.trace || []).filter((t) => {
      const k = `${t.rule_id}|${t.status}`;
      if (seen.has(k)) return false;
      seen.add(k);
      return true;
    });
    $("topbar-trace-count").textContent = dedup.length;

    // Variables bar
    $("vars-bar").innerHTML = [
      `corte=${r.cutoff_date}`,
      `version=${r.rule_version}`,
      `umbral=${cs.umbral_smmlv} SMMLV`,
      `tasa=${cs.total_contribution_rate_pct}%`,
      `empleador=${cop(cs.employer_contribution_cop)}`,
      `trabajador=${cop(cs.worker_contribution_cop)}`,
      `reglas=${dedup.length}`,
    ].map((x) => `<span class="var-pill">${esc(x)}</span>`).join("");

    requestAnimationFrame(drawWires);
  }

  function renderTraceDrawer(r) {
    const alerts = (r.affected_by_dispositions || []).filter((d) => d.affects_affiliate !== false);
    const seen = new Set();
    const trace = (r.trace || []).filter((t) => {
      const k = `${t.rule_id}|${t.status}`;
      if (seen.has(k)) return false;
      seen.add(k);
      return true;
    });

    const alertHtml = alerts.length
      ? alerts.map((d) => `
          <div class="trace-card alert">
            <strong>${esc(cleanArticle(d.article))} — ${esc(d.topic)}</strong>
            <p class="muted" style="margin:4px 0 0;font-size:12px">${esc(d.reason || d.risk_note || "")}</p>
          </div>`).join("")
      : `<p class="muted">Sin alertas jurídicas devueltas para este caso.</p>`;

    const traceHtml = trace.map((t) => `
      <div class="trace-card">
        <div style="display:flex;justify-content:space-between;gap:8px;align-items:center">
          <strong style="font-size:12.5px">${esc(t.rule_id)} · ${esc(t.title)}</strong>
          ${statusChip(t.status)}
        </div>
        <p style="margin:4px 0 0;font-size:12px;color:#4B5563">${esc(t.explanation || "")}</p>
        <small style="color:#2563EB;font-weight:500">${esc(cleanArticle(t.law_article))}</small>
      </div>`).join("");

    $("trace-drawer-body").innerHTML = `
      <div class="kv-2">
        <div class="kv-tile"><span>Régimen</span><strong>${esc(r.regime_label)}</strong></div>
        <div class="kv-tile"><span>Huella SHA-256</span><strong class="mono">${esc(String(r.result_hash || "").slice(0, 14))}…</strong></div>
      </div>
      <h4 style="margin:6px 0 2px;font-size:13px">Alertas jurídicas (${alerts.length})</h4>
      ${alertHtml}
      <h4 style="margin:10px 0 2px;font-size:13px">Reglas evaluadas (${trace.length})</h4>
      ${traceHtml}
    `;
  }

  /* -------------------- Cohorte / Impacto -------------------- */

  async function runSimulation() {
    const body = {
      base_version: $("imp-base").value,
      compare_version: $("imp-compare").value,
    };
    if ($("imp-use-override").checked) {
      body.overrides = { umbral_smmlv: Number($("imp-umbral").value) };
    }
    try {
      const sim = await api("/api/simulate", { method: "POST", body: JSON.stringify(body) });
      state.lastSimulation = sim;
      state.showAllDiffs = false;
      renderImpact(sim);
    } catch (err) {
      $("imp-kpis").innerHTML = `<div class="surface-card">Error: ${esc(err.message)}</div>`;
    }
  }

  function renderImpact(sim) {
    const pct = sim.total_evaluated ? (sim.total_changed / sim.total_evaluated) * 100 : 0;
    const dDisp = (sim.affected_by_dispositions_compare || 0) - (sim.affected_by_dispositions_base || 0);
    $("imp-kpis").innerHTML = `
      <div class="kpi-box"><span>Evaluados</span><strong>${num(sim.total_evaluated)}</strong><small>Cohorte sintética</small></div>
      <div class="kpi-box"><span>Afectados</span><strong>${num(sim.total_changed)}</strong><small>${num(pct, 1)}% del total</small></div>
      <div class="kpi-box"><span>Cambios de régimen</span><strong>${num(sim.regime_transitions_count)}</strong><small>Base → Comparación</small></div>
      <div class="kpi-box"><span>En devueltas</span><strong>${sim.affected_by_dispositions_base} → ${sim.affected_by_dispositions_compare}</strong><small>Delta: ${dDisp > 0 ? "+" : ""}${dDisp}</small></div>
    `;

    const baseDist = sim.base_regime_distribution || {};
    const compDist = sim.compare_regime_distribution || {};
    const keys = [...new Set([...Object.keys(baseDist), ...Object.keys(compDist)])];
    const maxVal = Math.max(1, ...keys.map((k) => Math.max(baseDist[k] || 0, compDist[k] || 0)));
    const rowH = 44;
    const labelW = 200;
    const barW = 580;

    const rows = keys.map((k, i) => {
      const y = 10 + i * rowH;
      const b = baseDist[k] || 0;
      const c = compDist[k] || 0;
      const d = c - b;
      const lbl = REGIME_SHORT[k] || k.replace(/_/g, " ");
      const dColor = d > 0 ? "#059669" : d < 0 ? "#DC2626" : "#6B7280";
      return `
        <g transform="translate(0,${y})">
          <text x="0" y="18" fill="#111827" font-size="12" font-weight="500">${esc(lbl)}</text>
          <rect x="${labelW}" y="5" width="${barW}" height="9" rx="4" fill="#F1F5F9"/>
          <rect x="${labelW}" y="5" width="${(b / maxVal) * barW}" height="9" rx="4" fill="#CBD5E1"/>
          <rect x="${labelW}" y="18" width="${barW}" height="9" rx="4" fill="#F1F5F9"/>
          <rect x="${labelW}" y="18" width="${(c / maxVal) * barW}" height="9" rx="4" fill="#2563EB"/>
          <text x="${labelW + barW + 14}" y="14" fill="#6B7280" font-size="11">${b}</text>
          <text x="${labelW + barW + 14}" y="27" fill="#111827" font-size="11" font-weight="600">${c}</text>
          <text x="${labelW + barW + 48}" y="21" fill="${dColor}" font-size="11.5" font-weight="600">(${d > 0 ? "+" : ""}${d})</text>
        </g>`;
    }).join("");
    $("imp-svg-chart").innerHTML = `<svg viewBox="0 0 880 ${20 + keys.length * rowH}">${rows}</svg>`;
    renderDiffTable();
  }

  function renderDiffTable() {
    const sim = state.lastSimulation;
    if (!sim) return;
    const q = ($("imp-search").value || "").toLowerCase().trim();
    const filter = $("imp-filter").value;
    let rows = sim.diffs || [];
    if (filter === "changed") rows = rows.filter((d) => d.changed);
    if (filter === "regime") rows = rows.filter((d) => d.regime_changed);
    if (q) rows = rows.filter((d) => `${d.affiliate_id} ${d.base_regime_label} ${d.compare_regime_label}`.toLowerCase().includes(q));

    const limit = state.showAllDiffs ? rows.length : 25;
    const shown = rows.slice(0, limit);
    $("imp-table-count").textContent = `Mostrando ${shown.length} de ${rows.length} afiliados`;
    $("imp-table-footer").hidden = rows.length <= limit;
    $("btn-show-all-diffs").textContent = `Ver todas las ${rows.length} filas`;

    $("imp-tbody").innerHTML = shown.map((d) => `
      <tr class="clickable" data-id="${esc(d.affiliate_id)}">
        <td class="mono">${esc(d.affiliate_id)}</td>
        <td>${d.age} años · ${d.sex === "F" ? "M" : "H"}</td>
        <td>${num(d.salary_smmlv, 1)} SMMLV</td>
        <td>${esc(d.base_regime_label)}</td>
        <td>${d.regime_changed ? `<span class="chip chip-blue">${esc(d.compare_regime_label)}</span>` : esc(d.compare_regime_label)}</td>
        <td class="num">${cop(d.benefit_delta_cop)}</td>
      </tr>`).join("");

    $("imp-tbody").querySelectorAll("tr.clickable").forEach((tr) => {
      tr.addEventListener("click", () => {
        const diff = (sim.diffs || []).find((x) => x.affiliate_id === tr.dataset.id);
        if (!diff) return;
        $("diff-modal-title").textContent = `${diff.affiliate_id} · Detalle de impacto`;
        $("diff-modal-body").innerHTML = `
          <div class="kv-2">
            <div class="kv-tile"><span>Régimen base</span><strong>${esc(diff.base_regime_label)}</strong></div>
            <div class="kv-tile"><span>Comparación</span><strong>${esc(diff.compare_regime_label)}</strong></div>
            <div class="kv-tile"><span>Beneficio base</span><strong>${cop(diff.base_benefit_cop)}</strong></div>
            <div class="kv-tile"><span>Beneficio comparación</span><strong>${cop(diff.compare_benefit_cop)}</strong></div>
          </div>
          <p style="font-size:12.5px;margin:0;color:#4B5563">${esc(diff.explanation || "Sin cambio.")}</p>
          <small class="muted">Reglas responsables: ${esc((diff.responsible_rules || []).join(", ") || "Ninguna")}</small>
        `;
        $("diff-modal").hidden = false;
      });
    });
  }

  /* -------------------- Reglas & Riesgo -------------------- */

  function renderCatalog() {
    $("rail-risk-count").textContent = state.dispositions.length;
    $("risk-count-badge").textContent = `${state.dispositions.length} devueltas`;
    $("risk-grid").innerHTML = state.dispositions.map((d) => `
      <div class="risk-card">
        <div class="risk-card-head">
          <strong style="font-size:12px">${esc(cleanArticle(d.article))}</strong>
          <span class="chip ${d.risk_level === "alto" ? "chip-coral" : "chip-amber"}">${esc(d.risk_level || "medio")}</span>
        </div>
        <h3>${esc(d.topic)}</h3>
        <p>${esc(d.summary || d.risk_note || "")}</p>
      </div>`).join("");

    const pillars = [...new Set(state.rules.map((r) => normalizePillar(r.pillar)))].sort();
    $("cat-pillar").innerHTML = `<option value="">Todos los pilares</option>` + pillars.map((p) => `<option value="${esc(p)}">${esc(p)}</option>`).join("");
    renderRulesTable();
  }

  function renderRulesTable() {
    const q = ($("cat-search").value || "").toLowerCase().trim();
    const pillar = $("cat-pillar").value;
    const status = $("cat-status").value;
    const rows = state.rules.filter((r) => {
      if (pillar && normalizePillar(r.pillar) !== pillar) return false;
      if (status && r.status !== status) return false;
      if (q && !`${r.id} ${r.title} ${r.law_article}`.toLowerCase().includes(q)) return false;
      return true;
    });
    $("cat-rules-count").textContent = `${rows.length} de ${state.rules.length} reglas`;
    $("cat-rules-tbody").innerHTML = rows.map((r) => `
      <tr>
        <td class="mono">${esc(r.id)}</td>
        <td>${esc(r.title)}</td>
        <td>${esc(normalizePillar(r.pillar))}</td>
        <td class="muted">${esc(cleanArticle(r.law_article))}</td>
        <td>${statusChip(r.status)}</td>
      </tr>`).join("");
  }

  /* -------------------- Aprobaciones & Auditoría -------------------- */

  async function loadAuditAndVersions() {
    try {
      const [vRes, aRes] = await Promise.all([api("/api/versions"), api("/api/audit")]);
      state.versions = vRes.versions || [];
      state.auditLog = aRes.audit_log || [];
      renderVersions();
      renderAudit();
    } catch (err) {
      showAudMsg(`Error cargando auditoría: ${err.message}`, true);
    }
  }

  function showAudMsg(msg, isErr = false) {
    const el = $("aud-feedback");
    el.hidden = false;
    el.textContent = msg;
    el.className = `inline-alert ${isErr ? "err" : "ok"}`;
  }

  function renderVersions() {
    $("aud-versions-grid").innerHTML = state.versions.map((v) => `
      <div class="version-card">
        <div class="version-head">
          <div>
            <strong style="font-size:14.5px">${esc(v.version_id)}</strong>
            <div class="muted" style="font-size:12px">${esc(v.label || "")}</div>
          </div>
          ${statusChip(v.status)}
        </div>
        <div class="hash-box">SHA-256: ${esc(v.sha256_fingerprint || "—")}</div>
        <div class="muted" style="font-size:11.5px">Maker: <strong>${esc(v.created_by || "—")}</strong> (${esc(v.created_by_role || "maker")})</div>
        <div class="version-actions">
          <button class="btn btn-outline btn-sm" data-action="submit" data-ver="${esc(v.version_id)}">Enviar</button>
          <button class="btn btn-primary btn-sm" data-action="approve" data-ver="${esc(v.version_id)}">Aprobar</button>
          <button class="btn btn-danger btn-sm" data-action="reject" data-ver="${esc(v.version_id)}">Rechazar</button>
        </div>
      </div>`).join("");

    $("aud-versions-grid").querySelectorAll("button[data-action]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await api("/api/versions/transition", {
            method: "POST",
            body: JSON.stringify({
              version_id: btn.dataset.ver,
              action: btn.dataset.action,
              actor: $("aud-actor").value.trim() || "usuario",
              role: $("aud-role").value,
              notes: $("aud-notes").value.trim(),
            }),
          });
          showAudMsg(`Acción "${btn.dataset.action}" aplicada a ${btn.dataset.ver}.`);
          loadAuditAndVersions();
        } catch (err) {
          showAudMsg(`Bloqueado (${err.status || "error"}): ${err.message}`, true);
        }
      });
    });
  }

  function renderAudit() {
    $("aud-count").textContent = `${state.auditLog.length} evento${state.auditLog.length === 1 ? "" : "s"}`;
    const list = [...state.auditLog].reverse();
    $("aud-timeline").innerHTML = list.map((e) => `
      <div class="tl-item">
        <div><strong>${esc(e.action)}</strong> · <span class="chip chip-neutral">${esc(e.version_id)}</span> <span class="muted">${esc(e.from_status || "—")} → ${esc(e.to_status || "—")}</span></div>
        <div class="tl-meta">${esc(e.actor)} (${esc(e.role)}) · ${esc(e.timestamp || "")} · <span class="mono">${esc(String(e.entry_hash || "").slice(0, 12))}</span></div>
      </div>`).join("") || `<p class="muted">Sin eventos.</p>`;
  }

  /* -------------------- Bootstrap -------------------- */

  async function init() {
    document.querySelectorAll(".rail-item").forEach((b) => b.addEventListener("click", () => switchView(b.dataset.view)));
    window.addEventListener("resize", () => requestAnimationFrame(drawWires));

    // Rail search jumps straight to Reglas
    $("rail-search").addEventListener("input", () => {
      const q = $("rail-search").value;
      $("cat-search").value = q;
      renderRulesTable();
      if (q.trim().length >= 2) switchView("reglas");
    });

    // Drawers & Modals
    $("btn-open-sim-drawer").addEventListener("click", () => { $("sim-drawer").hidden = false; });
    $("btn-close-sim").addEventListener("click", () => { $("sim-drawer").hidden = true; });
    $("sim-drawer").addEventListener("click", (e) => { if (e.target === $("sim-drawer")) $("sim-drawer").hidden = true; });

    const openTrace = () => { $("trace-drawer").hidden = false; };
    $("btn-open-trace").addEventListener("click", openTrace);
    $("node-alert-btn").addEventListener("click", openTrace);
    $("btn-close-trace").addEventListener("click", () => { $("trace-drawer").hidden = true; });
    $("trace-drawer").addEventListener("click", (e) => { if (e.target === $("trace-drawer")) $("trace-drawer").hidden = true; });

    $("diff-modal-close").addEventListener("click", () => { $("diff-modal").hidden = true; });
    $("diff-modal").addEventListener("click", (e) => { if (e.target === $("diff-modal")) $("diff-modal").hidden = true; });

    // Toggles
    $("toggle-vars").addEventListener("change", () => { $("vars-bar").hidden = !$("toggle-vars").checked; });
    $("toggle-v2").addEventListener("change", () => evaluateCurrent());

    // Scrubber inferior
    document.querySelectorAll(".stop-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        setCutoffUI(btn.dataset.cutoff);
        evaluateCurrent(null, btn.dataset.cutoff);
      });
    });

    // Preset selectors
    const onPresetChange = (id) => {
      const gc = state.goldenCases.find((g) => g.id === id);
      if (gc) {
        applyGoldenCase(gc);
        evaluateCurrent(gc.affiliate, gc.reference_cutoff_date || state.cutoff);
      }
    };
    $("flow-preset-select").addEventListener("change", () => onPresetChange($("flow-preset-select").value));
    $("sim-preset").addEventListener("change", () => onPresetChange($("sim-preset").value));

    $("sim-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      state.activePresetId = "SIM-CUSTOM";
      setCutoffUI($("sim-cutoff").value);
      await evaluateCurrent();
      $("sim-drawer").hidden = true;
      switchView("flujo");
    });
    $("btn-sim-reset").addEventListener("click", () => {
      onPresetChange("GC-001");
    });

    // Impacto
    $("imp-umbral").addEventListener("input", () => { $("imp-umbral-val").textContent = `${num($("imp-umbral").value, 1)} SMMLV`; });
    $("btn-run-sim").addEventListener("click", runSimulation);
    $("imp-search").addEventListener("input", renderDiffTable);
    $("imp-filter").addEventListener("change", () => { state.showAllDiffs = false; renderDiffTable(); });
    $("btn-show-all-diffs").addEventListener("click", () => { state.showAllDiffs = true; renderDiffTable(); });

    // Reglas
    $("cat-search").addEventListener("input", renderRulesTable);
    $("cat-pillar").addEventListener("change", renderRulesTable);
    $("cat-status").addEventListener("change", renderRulesTable);

    // Carga inicial
    try {
      const [rulesRes, dispRes, gcRes] = await Promise.all([
        api("/api/rules?version=v1"),
        api("/api/dispositions"),
        api("/api/golden-cases"),
      ]);
      state.rules = rulesRes.rules || [];
      state.dispositions = dispRes.dispositions || [];
      state.goldenCases = gcRes.golden_cases || [];

      const opts = state.goldenCases.map((gc) => `<option value="${esc(gc.id)}">${esc(gc.id)} — ${esc(gc.description.slice(0, 44))}</option>`).join("");
      $("flow-preset-select").innerHTML = opts;
      $("sim-preset").innerHTML = opts;
      renderCatalog();

      const rosa = state.goldenCases.find((g) => g.id === "GC-001") || state.goldenCases[0];
      if (rosa) {
        applyGoldenCase(rosa);
        await evaluateCurrent(rosa.affiliate, rosa.reference_cutoff_date);
      }
      runSimulation();
      loadAuditAndVersions();
    } catch (err) {
      $("node-in-meta").textContent = `Error de conexión: ${err.message}`;
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
