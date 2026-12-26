/* ============================================================================
   P18 · Motor Normativo Pensional — Frontend Vanilla JS (Prototipo 5)
   Nórdico Humano · Calma Digital · Sin build step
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
    showAllDiffs: false,
    cutoff: "2027-04-01",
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
    const s = String(raw).trim();
    return s.replace(/^Art\.\s+(Ley\s+)/i, "$1").replace(/^Art\.\s+(Art\.)/i, "$1");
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
      ahorro: "Ahorro Individual",
      fondo_ahorro: "Fondo de Ahorro",
      pension_vejez: "Pensión de Vejez",
      disposicion_devuelta: "Disposición Devuelta",
      general: "General",
    };
    if (map[key]) return map[key];
    const clean = key.replace(/_/g, " ");
    return clean.charAt(0).toUpperCase() + clean.slice(1);
  }

  const ACCAI_LABELS = {
    cuenta_individual_13_2: { label: "Cuenta individual", pct: "13,2%", cls: "terra" },
    fondo_ahorro_1_0: { label: "Fondo de ahorro", pct: "1,0%", cls: "sand" },
    administracion_max_0_8: { label: "Administración", pct: "0,8%", cls: "" },
    seguros_invalidez_muerte_max_1_0: { label: "Seguros inv./mte.", pct: "1,0%", cls: "" },
  };

  function statusPill(status) {
    const s = String(status || "").toLowerCase();
    if (s === "vigente" || s === "aprobada") return `<span class="pill pill-sage">Vigente</span>`;
    if (s === "devuelta") return `<span class="pill pill-terra">Devuelta</span>`;
    if (s.includes("revision")) return `<span class="pill pill-sand">En revisión</span>`;
    if (s === "rechazada") return `<span class="pill pill-terra">Rechazada</span>`;
    if (s === "borrador") return `<span class="pill pill-neutral">Borrador</span>`;
    const label = status ? String(status).charAt(0).toUpperCase() + String(status).slice(1).replace(/_/g, " ") : "Borrador";
    return `<span class="pill pill-neutral">${esc(label)}</span>`;
  }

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

  /* -------------------- Navegación lateral -------------------- */

  function switchView(viewName) {
    document.querySelectorAll(".nav-item").forEach((btn) => {
      const active = btn.dataset.view === viewName;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    });
    document.querySelectorAll(".view").forEach((sec) => {
      sec.hidden = sec.id !== `view-${viewName}`;
    });
    if (viewName === "impacto" && !state.lastSimulation) runSimulation();
    if (viewName === "auditoria") loadAuditAndVersions();
  }

  function setupNav() {
    document.querySelectorAll(".nav-item").forEach((btn) => {
      btn.addEventListener("click", () => switchView(btn.dataset.view));
    });
  }

  function setupAccordions() {
    document.querySelectorAll(".accordion-trigger").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = $(btn.dataset.target);
        const expanded = btn.getAttribute("aria-expanded") === "true";
        btn.setAttribute("aria-expanded", expanded ? "false" : "true");
        if (target) target.hidden = expanded;
      });
    });
  }

  /* -------------------- Presets y lectura del formulario -------------------- */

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

  function applyGoldenCaseToForm(gc) {
    if (!gc) return;
    const a = gc.affiliate || {};
    state.activePresetId = gc.id;
    $("sim-name").value = a.label || gc.id;
    $("sim-age").value = a.age ?? 52;
    $("sim-sex").value = a.sex || "F";
    $("sim-children").value = a.children ?? 0;
    $("sim-weeks").value = a.weeks_total ?? a.weeks_at_2027_04_01 ?? 0;
    $("sim-salary").value = a.salary_smmlv ?? 2.0;
    $("sim-year").value = a.evaluation_year ?? 2027;
    $("sim-poverty").checked = Boolean(a.in_poverty_or_vulnerability);
    $("sim-bond").checked = Boolean(a.has_pension_bond);
    $("sim-ethnic").checked = Boolean(a.ethnic_or_rural_community);
    if (gc.reference_cutoff_date) {
      state.cutoff = gc.reference_cutoff_date;
      if ([...$("sim-cutoff").options].some((o) => o.value === gc.reference_cutoff_date)) {
        $("sim-cutoff").value = gc.reference_cutoff_date;
      }
      document.querySelectorAll(".cutoff-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.cutoff === state.cutoff);
      });
    }
    if ($("sim-preset")) $("sim-preset").value = gc.id;
    document.querySelectorAll(".preset-chip").forEach((c) => {
      c.classList.toggle("active", c.dataset.id === gc.id);
    });
  }

  function renderPresetStrip() {
    const strip = $("hoy-preset-strip");
    const select = $("sim-preset");
    const featured = state.goldenCases.slice(0, 6);

    strip.innerHTML = featured
      .map((gc) => {
        const shortLabel = (gc.affiliate?.label || gc.id).split("·")[0].trim();
        return `<button class="preset-chip ${gc.id === state.activePresetId ? "active" : ""}" data-id="${esc(gc.id)}" type="button">${esc(shortLabel)} · ${esc(gc.id)}</button>`;
      })
      .join("");

    strip.querySelectorAll(".preset-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        const gc = state.goldenCases.find((g) => g.id === btn.dataset.id);
        if (gc) {
          applyGoldenCaseToForm(gc);
          evaluateCurrent(gc.affiliate, gc.reference_cutoff_date || state.cutoff);
        }
      });
    });

    select.innerHTML = state.goldenCases
      .map((gc) => `<option value="${esc(gc.id)}">${esc(gc.id)} — ${esc(gc.description.slice(0, 52))}</option>`)
      .join("");
    select.value = state.activePresetId;
  }

  /* -------------------- Evaluación y Vista "Hoy" -------------------- */

  async function evaluateCurrent(affiliateOverride = null, cutoffOverride = null) {
    const affiliate = affiliateOverride || getFormAffiliate();
    const version = $("sim-version")?.value || "v1";
    const cutoff = cutoffOverride || state.cutoff || "2027-04-01";
    state.cutoff = cutoff;

    const payload = {
      version,
      cutoff_date: cutoff,
      calculation_date: cutoff,
      affiliate,
    };

    try {
      const result = await api("/api/evaluate", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      state.currentEval = result;
      renderHoyView(result, affiliate);
      renderSimQuickResult(result);
    } catch (err) {
      $("hoy-sub").textContent = `Error: ${err.message}`;
    }
  }

  function renderHoyView(r, aff) {
    const label = (aff.label || r.affiliate_id || "Afiliado").split("·")[0].trim();
    const initials = label.slice(0, 2).toUpperCase();
    const weeksCur = Number(r.effective_weeks_at_cutoff ?? aff.weeks_total ?? 0);
    const weeksReq = Math.max(1, Number(r.required_weeks ?? 1300));
    const missing = Math.max(0, Number(r.weeks_missing_for_pension ?? weeksReq - weeksCur));
    const pct = Math.min(100, Math.max(0, (weeksCur / weeksReq) * 100));

    $("hoy-avatar").textContent = label.charAt(0).toUpperCase();
    $("sidebar-avatar").textContent = initials;
    $("sidebar-profile-name").textContent = `${label} · ${r.affiliate_id}`;
    $("sidebar-version-pill").textContent = `${r.rule_version} · Activo`;
    $("mobile-status").textContent = r.rule_version;

    $("hoy-title").textContent = `${label} · ${aff.age} años · ${num(weeksCur)} sem.`;
    $("hoy-sub").textContent = `${aff.sex === "F" ? "Mujer" : "Hombre"} · ${r.regime_label}`;

    const goalChip = $("hoy-goal-chip");
    if (missing <= 0) {
      goalChip.textContent = "Meta de semanas cumplida";
      goalChip.className = "status-chip status-chip-sage";
    } else {
      goalChip.textContent = `Faltan ${num(missing)} semanas para meta`;
      goalChip.className = "status-chip status-chip-terra";
    }
    $("hoy-sync-note").textContent = `Corte ${r.cutoff_date}`;

    // Track horizontal de progreso
    $("hoy-weeks-track").innerHTML = `
      <div class="track-markers">
        <span class="track-label-pill" style="left:${Math.max(12, Math.min(82, pct))}%">
          Actual: ${num(weeksCur)} sem. (${num(pct, 1)}%)
        </span>
        <span class="track-label-pill" style="left:92%">
          Meta: ${num(weeksReq)} sem. (${r.required_age || (aff.sex === "F" ? 57 : 62)} años)
        </span>
      </div>
      <div class="track-bar">
        <div class="track-fill" style="width:${Math.max(14, pct)}%">
          ${num(weeksCur)} semanas cotizadas
        </div>
        <span class="track-thumb" style="left:${Math.max(2, Math.min(98, pct))}%"></span>
        <span class="track-goal-dot" style="left:96%"></span>
      </div>
      <div class="track-axis">
        <span>0 sem.</span>
        <span>${num(Math.round(weeksReq / 2))} sem.</span>
        <span class="${missing > 0 ? "track-remaining" : "track-done"}">
          ${missing > 0 ? `${num(missing)} sem. restantes` : "Requisito alcanzado"}
        </span>
        <span>${num(weeksReq)} sem. meta</span>
      </div>
    `;

    // Donut SVG de aporte mensual
    const cs = r.contribution_split || {};
    const colpPct = Number(cs.colpensiones_pct || 0);
    const accaiPct = Number(cs.accai_pct || 0);
    const solPct = Number(cs.solidarity_fund_rate_pct || 0);
    const radius = 50;
    const circ = 2 * Math.PI * radius;
    const colpLen = (Math.max(0, Math.min(100, colpPct)) / 100) * circ;
    const accaiLen = (Math.max(0, Math.min(100, accaiPct)) / 100) * circ;
    const totalCop = Number(cs.total_monthly_contribution_cop || 0);

    $("hoy-donut-container").innerHTML = `
      <div class="donut-legend">
        <div class="donut-legend-row">
          <i class="dot dot-sage"></i>
          <span>Colpensiones · <strong>${num(colpPct, 1)}%</strong></span>
        </div>
        <div class="donut-legend-row">
          <i class="dot dot-terra"></i>
          <span>ACCAI complementario · <strong>${num(accaiPct, 1)}%</strong></span>
        </div>
        ${solPct > 0 ? `<div class="donut-legend-row"><i class="dot dot-sand"></i><span>Fondo solidaridad · <strong>${num(solPct, 2)}%</strong></span></div>` : ""}
      </div>
      <div class="donut-svg-wrap">
        <svg viewBox="0 0 128 128" width="136" height="136" aria-label="Composición del aporte mensual">
          <circle cx="64" cy="64" r="${radius}" fill="none" stroke="#EDF0ED" stroke-width="11" />
          <circle cx="64" cy="64" r="${radius}" fill="none" stroke="#4A6F5E" stroke-width="11"
            stroke-dasharray="${colpLen} ${circ}" transform="rotate(-90 64 64)" stroke-linecap="round" />
          ${accaiLen > 0.5 ? `<circle cx="64" cy="64" r="${radius}" fill="none" stroke="#C06C52" stroke-width="11"
            stroke-dasharray="${accaiLen} ${circ}" stroke-dashoffset="${-colpLen}" transform="rotate(-90 64 64)" />` : ""}
        </svg>
        <div class="donut-center">
          <strong>${cop(totalCop)}</strong>
          <span>/ mes</span>
        </div>
      </div>
    `;

    // Mini barras limpias (ACCAI formateado con decimales y %)
    const bd = cs.accai_breakdown_cop || {};
    const rows = [
      { label: `Colpensiones (${num(cs.colpensiones_base_smmlv || 0, 2)} SMMLV)`, val: cs.colpensiones_monthly_cop || 0, max: Math.max(totalCop, 1), cls: "" },
    ];
    Object.entries(bd).forEach(([k, v]) => {
      const meta = ACCAI_LABELS[k] || { label: k.replace(/_/g, " "), pct: "", cls: "terra" };
      rows.push({
        label: meta.pct ? `${meta.label} · ${meta.pct}` : meta.label,
        val: Number(v || 0),
        max: Math.max(Number(cs.accai_monthly_cop || 0), 1),
        cls: meta.cls,
      });
    });

    $("hoy-breakdown-bars").innerHTML = rows
      .map((row) => {
        const w = Math.max(row.val > 0 ? 6 : 0, Math.min(100, (row.val / row.max) * 100));
        return `
          <div class="bar-row">
            <span class="bar-row-label" title="${esc(row.label)}">${esc(row.label)}</span>
            <div class="bar-row-track"><div class="bar-row-fill ${row.cls}" style="width:${w}%"></div></div>
            <span class="bar-row-val">${cop(row.val)}</span>
          </div>
        `;
      })
      .join("");

    // Acordeón 1: Régimen asignado
    $("acc-regime-pill").textContent = r.regime_label;
    $("acc-regime-body").innerHTML = `
      <div class="kv-grid">
        <div class="kv-item"><span class="kv-label">Pensión estimada / mes</span><span class="kv-val">${cop(r.estimated_monthly_benefit_cop)}</span></div>
        <div class="kv-item"><span class="kv-label">En SMMLV</span><span class="kv-val">${num(r.estimated_monthly_benefit_smmlv, 2)} SMMLV</span></div>
        <div class="kv-item"><span class="kv-label">Umbral aplicado</span><span class="kv-val">${num(cs.umbral_smmlv, 1)} SMMLV</span></div>
        <div class="kv-item"><span class="kv-label">Aporte empleador / trabajador</span><span class="kv-val">${cop(cs.employer_contribution_cop)} / ${cop(cs.worker_contribution_cop)}</span></div>
      </div>
      <p class="trace-item-body" style="margin-top:12px">${esc(r.summary_explanation || "")}</p>
    `;

    // Acordeón 2: Alertas jurídicas (prefijo Art. limpio)
    const affecting = (r.affected_by_dispositions || []).filter((d) => d.affects_affiliate !== false);
    $("acc-alerts-title").textContent = `${affecting.length} alerta${affecting.length === 1 ? "" : "s"} jurídica${affecting.length === 1 ? "" : "s"}`;
    $("acc-alerts-pill").textContent = affecting.length > 0 ? `${affecting.length} pendiente${affecting.length === 1 ? "" : "s"}` : "Sin alertas";
    $("acc-alerts-pill").className = `pill ${affecting.length > 0 ? "pill-terra" : "pill-sage"}`;
    $("acc-alerts-body").innerHTML = affecting.length
      ? `<div class="alert-list">${affecting
          .map(
            (d) => `
            <div class="alert-row">
              <div class="alert-row-title">${esc(cleanArticle(d.article))} — ${esc(d.topic)}</div>
              <p class="alert-row-desc">${esc(d.reason || d.risk_note || "")}</p>
            </div>`
          )
          .join("")}</div>`
      : `<p class="muted">Ninguna de las 9 disposiciones devueltas afecta este escenario.</p>`;

    // Acordeón 3: Traza auditable (deduplicada por rule_id + estado)
    const seen = new Set();
    const trace = (r.trace || []).filter((t) => {
      const key = `${t.rule_id}|${t.status}`;
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    });
    $("acc-trace-meta").textContent = `${trace.length} reglas · SHA-256 ${String(r.result_hash || "").slice(0, 10)}`;
    $("acc-trace-body").innerHTML = `
      <div class="trace-list">
        ${trace
          .map(
            (t) => `
            <div class="trace-item">
              <div class="trace-item-head">
                <span class="trace-item-title">${esc(t.rule_id)} · ${esc(t.title)}</span>
                <div style="display:flex;gap:6px">
                  ${statusPill(t.status)}
                  <span class="pill ${t.matched ? "pill-sage" : "pill-neutral"}">${t.matched ? "Aplica" : "No aplica"}</span>
                </div>
              </div>
              <p class="trace-item-body">${esc(t.explanation || "")}</p>
              <span class="trace-cite">${esc(cleanArticle(t.law_article))}</span>
            </div>`
          )
          .join("")}
      </div>
    `;
  }

  function renderSimQuickResult(r) {
    const cs = r.contribution_split || {};
    $("sim-quick-result").innerHTML = `
      <h3 class="card-title">Resultado instantáneo</h3>
      <div style="margin-bottom:14px">
        <span class="pill pill-sage">${esc(r.regime_label)}</span>
      </div>
      <div class="kv-grid" style="grid-template-columns:1fr 1fr">
        <div class="kv-item"><span class="kv-label">Pensión estimada</span><span class="kv-val">${cop(r.estimated_monthly_benefit_cop)}</span></div>
        <div class="kv-item"><span class="kv-label">Aporte mensual</span><span class="kv-val">${cop(cs.total_monthly_contribution_cop)}</span></div>
        <div class="kv-item"><span class="kv-label">Semanas exigidas</span><span class="kv-val">${num(r.required_weeks)}</span></div>
        <div class="kv-item"><span class="kv-label">Faltantes</span><span class="kv-val">${num(r.weeks_missing_for_pension)}</span></div>
      </div>
      <p class="trace-item-body" style="margin-top:14px">${esc(r.summary_explanation || "")}</p>
      <p class="mono muted" style="margin-top:10px">SHA-256: ${esc(String(r.result_hash || "").slice(0, 24))}…</p>
    `;
  }

  /* -------------------- Impacto normativo (SVG nativo) -------------------- */

  async function runSimulation() {
    const base = $("imp-base").value;
    const compare = $("imp-compare").value;
    const useOv = $("imp-use-override").checked;
    const body = { base_version: base, compare_version: compare };
    if (useOv) {
      body.overrides = { umbral_smmlv: Number($("imp-umbral").value) };
    }
    try {
      const sim = await api("/api/simulate", { method: "POST", body: JSON.stringify(body) });
      state.lastSimulation = sim;
      state.showAllDiffs = false;
      renderImpact(sim);
    } catch (err) {
      $("imp-kpis").innerHTML = `<div class="card"><span class="muted">Error: ${esc(err.message)}</span></div>`;
    }
  }

  function renderImpact(sim) {
    const pct = sim.total_evaluated ? (sim.total_changed / sim.total_evaluated) * 100 : 0;
    const dispDelta = (sim.affected_by_dispositions_compare || 0) - (sim.affected_by_dispositions_base || 0);

    $("imp-kpis").innerHTML = `
      <div class="kpi-card">
        <div class="kpi-label">Afiliados evaluados</div>
        <div class="kpi-value">${num(sim.total_evaluated)}</div>
        <div class="kpi-sub">Cohorte sintética</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Afectados</div>
        <div class="kpi-value">${num(sim.total_changed)}</div>
        <div class="kpi-sub">${num(pct, 1)}% de la cohorte</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Cambios de régimen</div>
        <div class="kpi-value">${num(sim.regime_transitions_count)}</div>
        <div class="kpi-sub">Base → Comparación</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">En disposiciones devueltas</div>
        <div class="kpi-value">${sim.affected_by_dispositions_base} → ${sim.affected_by_dispositions_compare}</div>
        <div class="kpi-sub">Delta: ${dispDelta > 0 ? "+" : ""}${dispDelta}</div>
      </div>
    `;

    // Gráfico SVG nativo ancho completo (sin espacio muerto)
    const baseDist = sim.base_regime_distribution || {};
    const compDist = sim.compare_regime_distribution || {};
    const keys = [...new Set([...Object.keys(baseDist), ...Object.keys(compDist)])];
    const maxVal = Math.max(1, ...keys.map((k) => Math.max(baseDist[k] || 0, compDist[k] || 0)));

    const rowH = 48;
    const padTop = 10;
    const svgH = padTop + keys.length * rowH + 10;
    const labelW = 240;
    const barMaxW = 540;

    const REGIME_SHORT = {
      pilar_contributivo_ahorro_complementario: "Ahorro Compl. (ACCAI)",
      pilar_contributivo_prima_media: "Prima Media",
      regimen_transicion: "Transición (Ley 100)",
      pilar_solidario: "Pilar Solidario",
      pilar_semicontributivo: "Semicontributivo",
    };

    const svgRows = keys
      .map((k, i) => {
        const y = padTop + i * rowH;
        const b = baseDist[k] || 0;
        const c = compDist[k] || 0;
        const d = c - b;
        const bw = (b / maxVal) * barMaxW;
        const cw = (c / maxVal) * barMaxW;
        const dTxt = d === 0 ? "0" : d > 0 ? `+${d}` : `${d}`;
        const dColor = d > 0 ? "#4A6F5E" : d < 0 ? "#C06C52" : "#7C8982";
        const shortName =
          REGIME_SHORT[k] ||
          k.replace("Pilar Contributivo — ", "").replace("Régimen de ", "").replace(/_/g, " ");
        return `
          <g transform="translate(0, ${y})">
            <text x="0" y="19" fill="#26302B" font-size="12.5" font-weight="500">${esc(shortName)}</text>
            <rect x="${labelW}" y="6" width="${barMaxW}" height="10" rx="5" fill="#EDF0ED"/>
            <rect x="${labelW}" y="6" width="${bw}" height="10" rx="5" fill="#B8C4BC"/>
            <rect x="${labelW}" y="20" width="${barMaxW}" height="10" rx="5" fill="#EDF0ED"/>
            <rect x="${labelW}" y="20" width="${cw}" height="10" rx="5" fill="#4A6F5E"/>
            <text x="${labelW + barMaxW + 14}" y="15" fill="#58665F" font-size="11.5">${b}</text>
            <text x="${labelW + barMaxW + 14}" y="29" fill="#26302B" font-size="11.5" font-weight="600">${c}</text>
            <text x="${labelW + barMaxW + 52}" y="23" fill="${dColor}" font-size="12" font-weight="600">(${dTxt})</text>
          </g>
        `;
      })
      .join("");

    $("imp-svg-chart").innerHTML = `<svg viewBox="0 0 880 ${svgH}" role="img" aria-label="Comparación de distribución por régimen">${svgRows}</svg>`;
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
    if (q) {
      rows = rows.filter(
        (d) =>
          String(d.affiliate_id).toLowerCase().includes(q) ||
          String(d.base_regime_label).toLowerCase().includes(q) ||
          String(d.compare_regime_label).toLowerCase().includes(q)
      );
    }

    const totalFiltered = rows.length;
    const limit = state.showAllDiffs ? totalFiltered : 25;
    const shown = rows.slice(0, limit);

    $("imp-table-count").textContent = `Mostrando ${shown.length} de ${totalFiltered} afiliados`;
    const footer = $("imp-table-footer");
    footer.hidden = totalFiltered <= limit;
    $("btn-show-all-diffs").textContent = `Ver todas las ${totalFiltered} filas`;

    $("imp-tbody").innerHTML = shown
      .map(
        (d) => `
        <tr class="clickable" data-id="${esc(d.affiliate_id)}">
          <td class="mono">${esc(d.affiliate_id)}</td>
          <td>${d.age} años · ${d.sex === "F" ? "M" : "H"}</td>
          <td>${num(d.salary_smmlv, 1)} SMMLV</td>
          <td>${esc(d.base_regime_label)}</td>
          <td>${d.regime_changed ? `<span class="pill pill-sage">${esc(d.compare_regime_label)}</span>` : esc(d.compare_regime_label)}</td>
          <td class="num">${cop(d.benefit_delta_cop)}</td>
        </tr>`
      )
      .join("");

    $("imp-tbody").querySelectorAll("tr.clickable").forEach((tr) => {
      tr.addEventListener("click", () => {
        const diff = (sim.diffs || []).find((x) => x.affiliate_id === tr.dataset.id);
        if (diff) openDiffModal(diff);
      });
    });
  }

  function openDiffModal(d) {
    $("diff-modal-title").textContent = `${d.affiliate_id} · Detalle de impacto`;
    $("diff-modal-body").innerHTML = `
      <div class="kv-grid">
        <div class="kv-item"><span class="kv-label">Régimen base</span><span class="kv-val">${esc(d.base_regime_label)}</span></div>
        <div class="kv-item"><span class="kv-label">Régimen comparación</span><span class="kv-val">${esc(d.compare_regime_label)}</span></div>
        <div class="kv-item"><span class="kv-label">Beneficio base</span><span class="kv-val">${cop(d.base_benefit_cop)}</span></div>
        <div class="kv-item"><span class="kv-label">Beneficio comparación</span><span class="kv-val">${cop(d.compare_benefit_cop)}</span></div>
      </div>
      <p class="trace-item-body" style="margin-top:14px">${esc(d.explanation || "Sin cambio en el escenario comparado.")}</p>
      <p class="muted" style="font-size:12px;margin-top:10px">Reglas responsables: ${esc((d.responsible_rules || []).join(", ") || "Ninguna")}</p>
    `;
    $("diff-modal").hidden = false;
  }

  /* -------------------- Catálogo -------------------- */

  function renderCatalog() {
    $("cat-devueltas-count").textContent = `${state.dispositions.length} devueltas`;
    $("cat-dispositions-grid").innerHTML = state.dispositions
      .map(
        (d) => `
        <div class="disp-card">
          <div class="disp-head">
            <span class="disp-article">${esc(cleanArticle(d.article))}</span>
            <span class="pill ${d.risk_level === "alto" ? "pill-terra" : "pill-sand"}">${esc(d.risk_level || "medio")}</span>
          </div>
          <h3 class="disp-topic">${esc(d.topic)}</h3>
          <p class="disp-summary">${esc(d.summary || d.risk_note || "")}</p>
        </div>`
      )
      .join("");

    // Pilares normalizados sin duplicados de mayúsculas/minúsculas
    const pillars = [...new Set(state.rules.map((r) => normalizePillar(r.pillar)))].sort();
    $("cat-pillar").innerHTML =
      `<option value="">Todos los pilares</option>` +
      pillars.map((p) => `<option value="${esc(p)}">${esc(p)}</option>`).join("");

    renderRulesTable();
  }

  function renderRulesTable() {
    const q = ($("cat-search").value || "").toLowerCase().trim();
    const pillar = $("cat-pillar").value;
    const status = $("cat-status").value;

    const filtered = state.rules.filter((r) => {
      if (pillar && normalizePillar(r.pillar) !== pillar) return false;
      if (status && r.status !== status) return false;
      if (q) {
        const hay = `${r.id} ${r.title} ${r.law_article}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    $("cat-rules-count").textContent = `${filtered.length} de ${state.rules.length} reglas`;
    $("cat-rules-tbody").innerHTML = filtered
      .map(
        (r) => `
        <tr>
          <td class="mono">${esc(r.id)}</td>
          <td>${esc(r.title)}</td>
          <td>${esc(normalizePillar(r.pillar))}</td>
          <td class="muted">${esc(cleanArticle(r.law_article))}</td>
          <td>${statusPill(r.status)}</td>
        </tr>`
      )
      .join("");
  }

  /* -------------------- Versiones y auditoría -------------------- */

  async function loadAuditAndVersions() {
    try {
      const [vRes, aRes] = await Promise.all([api("/api/versions"), api("/api/audit")]);
      state.versions = vRes.versions || [];
      state.auditLog = aRes.audit_log || [];
      renderVersions();
      renderAudit();
    } catch (err) {
      showAudFeedback(`Error cargando auditoría: ${err.message}`, true);
    }
  }

  function showAudFeedback(msg, isErr = false) {
    const el = $("aud-feedback");
    el.hidden = false;
    el.textContent = msg;
    el.className = `toast-inline ${isErr ? "err" : "ok"}`;
  }

  function renderVersions() {
    $("aud-versions-grid").innerHTML = state.versions
      .map(
        (v) => `
        <div class="version-card">
          <div class="version-head">
            <div>
              <div class="version-id">${esc(v.version_id)}</div>
              <div class="muted" style="font-size:12px">${esc(v.label || "")}</div>
            </div>
            ${statusPill(v.status)}
          </div>
          <p class="disp-summary">${esc(v.description || "")}</p>
          <div class="hash-box">SHA-256: ${esc(v.sha256_fingerprint || "—")}</div>
          <div class="muted" style="font-size:11.5px">
            Creado por: <strong>${esc(v.created_by || "—")}</strong> (${esc(v.created_by_role || "maker")})
            ${v.reviewed_by ? ` · Revisado por: <strong>${esc(v.reviewed_by)}</strong>` : ""}
          </div>
          <div class="version-actions">
            <button class="btn btn-ghost btn-sm" data-action="submit" data-ver="${esc(v.version_id)}">Enviar a revisión</button>
            <button class="btn btn-primary btn-sm" data-action="approve" data-ver="${esc(v.version_id)}">Aprobar</button>
            <button class="btn btn-terra btn-sm" data-action="reject" data-ver="${esc(v.version_id)}">Rechazar</button>
          </div>
        </div>`
      )
      .join("");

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
          showAudFeedback(`Acción "${btn.dataset.action}" registrada sobre ${btn.dataset.ver}.`);
          loadAuditAndVersions();
        } catch (err) {
          showAudFeedback(`Bloqueado (${err.status || "error"}): ${err.message}`, true);
        }
      });
    });
  }

  function renderAudit() {
    $("aud-count").textContent = `${state.auditLog.length} evento${state.auditLog.length === 1 ? "" : "s"}`;
    const list = [...state.auditLog].reverse();
    $("aud-timeline").innerHTML = list.length
      ? list
          .map(
            (e) => `
            <div class="audit-entry">
              <div class="audit-entry-head">
                <strong>${esc(e.action)}</strong>
                <span class="pill pill-neutral">${esc(e.version_id)}</span>
                <span class="muted">${esc(e.from_status || "—")} → ${esc(e.to_status || "—")}</span>
              </div>
              <div class="audit-entry-meta">
                ${esc(e.actor)} (${esc(e.role)}) · ${esc(e.timestamp || "")} · hash <span class="mono">${esc(String(e.entry_hash || "").slice(0, 12))}</span>
              </div>
            </div>`
          )
          .join("")
      : `<p class="muted">Sin eventos registrados aún.</p>`;
  }

  /* -------------------- Bootstrap -------------------- */

  async function init() {
    setupNav();
    setupAccordions();

    // Events: cutoffs en Hoy
    document.querySelectorAll(".cutoff-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".cutoff-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.cutoff = btn.dataset.cutoff;
        $("sim-cutoff").value = state.cutoff;
        evaluateCurrent(null, state.cutoff);
      });
    });

    // Events: Simulador
    $("sim-preset").addEventListener("change", () => {
      const gc = state.goldenCases.find((g) => g.id === $("sim-preset").value);
      if (gc) {
        applyGoldenCaseToForm(gc);
        evaluateCurrent(gc.affiliate, gc.reference_cutoff_date || state.cutoff);
      }
    });
    $("sim-form").addEventListener("submit", (e) => {
      e.preventDefault();
      state.activePresetId = "SIM-CUSTOM";
      state.cutoff = $("sim-cutoff").value;
      evaluateCurrent();
    });
    $("btn-evaluate-goto").addEventListener("click", async () => {
      state.cutoff = $("sim-cutoff").value;
      await evaluateCurrent();
      switchView("hoy");
    });
    $("btn-sim-reset").addEventListener("click", () => {
      const rosa = state.goldenCases.find((g) => g.id === "GC-001") || state.goldenCases[0];
      if (rosa) {
        applyGoldenCaseToForm(rosa);
        evaluateCurrent(rosa.affiliate, rosa.reference_cutoff_date);
      }
    });

    // Events: Impacto
    $("imp-umbral").addEventListener("input", () => {
      $("imp-umbral-val").textContent = `${num($("imp-umbral").value, 1)} SMMLV`;
    });
    $("btn-run-sim").addEventListener("click", runSimulation);
    $("imp-search").addEventListener("input", renderDiffTable);
    $("imp-filter").addEventListener("change", () => {
      state.showAllDiffs = false;
      renderDiffTable();
    });
    $("btn-show-all-diffs").addEventListener("click", () => {
      state.showAllDiffs = true;
      renderDiffTable();
    });

    // Events: Catálogo
    $("cat-search").addEventListener("input", renderRulesTable);
    $("cat-pillar").addEventListener("change", renderRulesTable);
    $("cat-status").addEventListener("change", renderRulesTable);

    // Modal
    $("diff-modal-close").addEventListener("click", () => {
      $("diff-modal").hidden = true;
    });
    $("diff-modal").addEventListener("click", (e) => {
      if (e.target === $("diff-modal")) $("diff-modal").hidden = true;
    });

    // Carga inicial en paralelo
    try {
      const [rulesRes, dispRes, gcRes] = await Promise.all([
        api("/api/rules?version=v1"),
        api("/api/dispositions"),
        api("/api/golden-cases"),
      ]);
      state.rules = rulesRes.rules || [];
      state.dispositions = dispRes.dispositions || [];
      state.goldenCases = gcRes.golden_cases || [];

      renderPresetStrip();
      renderCatalog();

      const rosa = state.goldenCases.find((g) => g.id === "GC-001") || state.goldenCases[0];
      if (rosa) {
        applyGoldenCaseToForm(rosa);
        await evaluateCurrent(rosa.affiliate, rosa.reference_cutoff_date);
      }
      // Precargar Impacto y Auditoría para cambio instantáneo de pestañas
      runSimulation();
      loadAuditAndVersions();
    } catch (err) {
      $("hoy-sub").textContent = `No se pudo conectar con la API: ${err.message}`;
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
