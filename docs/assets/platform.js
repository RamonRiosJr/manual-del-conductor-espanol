(function () {
  "use strict";

  const root = document.getElementById("platformApp");
  if (!root) return;
  const SLUG = root.dataset.slug || "utah";

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderSignSVG(sign) {
    const s = sign.svg || {};
    const kind = s.kind || "rect";
    if (kind === "octagon") {
      return `<svg viewBox="0 0 120 120" aria-label="${esc(sign.en_label)}">
        <polygon points="36,6 84,6 114,36 114,84 84,114 36,114 6,84 6,36" fill="${s.bg}" stroke="#ffffff" stroke-width="4"/>
        <text x="60" y="69" text-anchor="middle" fill="${s.fg}" font-size="28" font-weight="900" font-family="Arial,sans-serif">${esc(s.text)}</text>
      </svg>`;
    }
    if (kind === "yield") {
      return `<svg viewBox="0 0 120 120" aria-label="${esc(sign.en_label)}">
        <polygon points="8,14 112,14 60,108" fill="${s.bg}" stroke="${s.stroke}" stroke-width="11" stroke-linejoin="round"/>
        <polygon points="22,23 98,23 60,92" fill="#ffffff"/>
        <text x="60" y="45" text-anchor="middle" fill="${s.fg}" font-size="16" font-weight="900" font-family="Arial,sans-serif">YIELD</text>
      </svg>`;
    }
    if (kind === "dne") {
      return `<svg viewBox="0 0 120 120" aria-label="${esc(sign.en_label)}">
        <rect x="6" y="6" width="108" height="108" rx="10" fill="#ffffff" stroke="#111827" stroke-width="3"/>
        <circle cx="60" cy="60" r="46" fill="#dc2626"/>
        <rect x="22" y="51" width="76" height="18" fill="#ffffff" rx="2"/>
        <text x="60" y="38" text-anchor="middle" fill="#ffffff" font-size="13" font-weight="900" font-family="Arial,sans-serif">DO NOT</text>
        <text x="60" y="88" text-anchor="middle" fill="#ffffff" font-size="14" font-weight="900" font-family="Arial,sans-serif">ENTER</text>
      </svg>`;
    }
    if (kind === "rect") {
      return `<svg viewBox="0 0 120 120" aria-label="${esc(sign.en_label)}">
        <rect x="8" y="20" width="104" height="80" rx="8" fill="${s.bg}" stroke="${s.border || '#ffffff'}" stroke-width="4"/>
        <text x="60" y="55" text-anchor="middle" fill="${s.fg}" font-size="19" font-weight="900" font-family="Arial,sans-serif">${esc((s.lines || [])[0] || "")}</text>
        <text x="60" y="80" text-anchor="middle" fill="${s.fg}" font-size="21" font-weight="900" font-family="Arial,sans-serif">${esc((s.lines || [])[1] || "")}</text>
      </svg>`;
    }
    if (kind === "oneway") {
      return `<svg viewBox="0 0 120 120" aria-label="ONE WAY">
        <rect x="6" y="28" width="108" height="64" rx="6" fill="#111827" stroke="#ffffff" stroke-width="3"/>
        <polygon points="18,45 78,45 78,34 104,60 78,86 78,75 18,75" fill="#ffffff"/>
        <text x="53" y="64" text-anchor="middle" fill="#111827" font-size="12.5" font-weight="900" font-family="Arial,sans-serif">ONE WAY</text>
      </svg>`;
    }
    if (kind === "speed") {
      return `<svg viewBox="0 0 120 120" aria-label="SPEED LIMIT">
        <rect x="20" y="6" width="80" height="108" rx="7" fill="#ffffff" stroke="#111827" stroke-width="4"/>
        <text x="60" y="30" text-anchor="middle" fill="#111827" font-size="14" font-weight="900" font-family="Arial,sans-serif">SPEED</text>
        <text x="60" y="47" text-anchor="middle" fill="#111827" font-size="14" font-weight="900" font-family="Arial,sans-serif">LIMIT</text>
        <text x="60" y="96" text-anchor="middle" fill="#111827" font-size="44" font-weight="900" font-family="Arial,sans-serif">${esc(s.mph || "55")}</text>
      </svg>`;
    }
    if (kind === "keepright") {
      return `<svg viewBox="0 0 120 120" aria-label="KEEP RIGHT">
        <rect x="20" y="6" width="80" height="108" rx="7" fill="#ffffff" stroke="#111827" stroke-width="4"/>
        <text x="60" y="26" text-anchor="middle" fill="#111827" font-size="13" font-weight="900">KEEP</text>
        <text x="60" y="41" text-anchor="middle" fill="#111827" font-size="13" font-weight="900">RIGHT</text>
        <rect x="52" y="50" width="16" height="30" rx="8" fill="#111827"/>
        <path d="M 36,96 Q 36,68 78,68" fill="none" stroke="#111827" stroke-width="6" stroke-linecap="round"/>
        <polygon points="75,58 92,68 75,78" fill="#111827"/>
      </svg>`;
    }
    if (kind === "centerlane") {
      return `<svg viewBox="0 0 120 120" aria-label="CENTER LANE ONLY">
        <rect x="20" y="6" width="80" height="108" rx="7" fill="#ffffff" stroke="#111827" stroke-width="4"/>
        <text x="60" y="23" text-anchor="middle" fill="#111827" font-size="10.5" font-weight="900">CENTER</text>
        <text x="60" y="34" text-anchor="middle" fill="#111827" font-size="10.5" font-weight="900">LANE</text>
        <path d="M 45,92 L 45,62 Q 45,50 32,50" fill="none" stroke="#111827" stroke-width="5"/>
        <polygon points="34,43 24,50 34,57" fill="#111827"/>
        <path d="M 75,40 L 75,68 Q 75,80 88,80" fill="none" stroke="#111827" stroke-width="5"/>
        <polygon points="86,73 96,80 86,87" fill="#111827"/>
        <text x="60" y="106" text-anchor="middle" fill="#111827" font-size="11" font-weight="900">ONLY</text>
      </svg>`;
    }
    if (kind === "prohibit") {
      let inner = "";
      if (s.symbol === "left") inner = `<path d="M 76,80 L 76,50 L 42,50" fill="none" stroke="#111827" stroke-width="8"/><polygon points="46,38 30,50 46,62" fill="#111827"/>`;
      else if (s.symbol === "right") inner = `<path d="M 44,80 L 44,50 L 78,50" fill="none" stroke="#111827" stroke-width="8"/><polygon points="74,38 90,50 74,62" fill="#111827"/>`;
      else if (s.symbol === "uturn") inner = `<path d="M 76,82 L 76,48 A 16,16 0 0,0 44,48 L 44,74" fill="none" stroke="#111827" stroke-width="8"/><polygon points="34,68 44,86 54,68" fill="#111827"/>`;
      else if (s.symbol === "bike") inner = `<circle cx="42" cy="70" r="11" fill="none" stroke="#111827" stroke-width="4"/><circle cx="78" cy="70" r="11" fill="none" stroke="#111827" stroke-width="4"/><path d="M 42,70 L 56,52 L 78,70 M 56,52 L 64,70 L 42,70" fill="none" stroke="#111827" stroke-width="3.5"/>`;
      else inner = `<rect x="30" y="48" width="42" height="24" fill="#111827" rx="2"/><rect x="74" y="54" width="16" height="18" fill="#111827" rx="2"/><circle cx="42" cy="76" r="6" fill="#111827"/><circle cx="80" cy="76" r="6" fill="#111827"/>`;
      return `<svg viewBox="0 0 120 120" aria-label="${esc(sign.en_label)}">
        <rect x="6" y="6" width="108" height="108" rx="10" fill="#ffffff" stroke="#111827" stroke-width="3"/>
        ${inner}
        <circle cx="60" cy="60" r="40" fill="none" stroke="#dc2626" stroke-width="9"/>
        <line x1="32" y1="32" x2="88" y2="88" stroke="#dc2626" stroke-width="9"/>
      </svg>`;
    }
    if (kind === "pennant") {
      return `<svg viewBox="0 0 120 120" aria-label="NO PASSING ZONE">
        <polygon points="10,20 112,60 10,100" fill="#facc15" stroke="#111827" stroke-width="4" stroke-linejoin="round"/>
        <text x="36" y="52" text-anchor="middle" fill="#111827" font-size="11" font-weight="900">NO</text>
        <text x="43" y="65" text-anchor="middle" fill="#111827" font-size="11" font-weight="900">PASSING</text>
        <text x="38" y="78" text-anchor="middle" fill="#111827" font-size="11" font-weight="900">ZONE</text>
      </svg>`;
    }
    if (kind === "rr") {
      return `<svg viewBox="0 0 120 120" aria-label="RAILROAD CROSSING">
        <circle cx="60" cy="60" r="52" fill="#facc15" stroke="#111827" stroke-width="4"/>
        <line x1="26" y1="26" x2="94" y2="94" stroke="#111827" stroke-width="9"/>
        <line x1="94" y1="26" x2="26" y2="94" stroke="#111827" stroke-width="9"/>
        <text x="27" y="68" text-anchor="middle" fill="#111827" font-size="24" font-weight="900">R</text>
        <text x="93" y="68" text-anchor="middle" fill="#111827" font-size="24" font-weight="900">R</text>
      </svg>`;
    }
    if (kind === "pentagon") {
      return `<svg viewBox="0 0 120 120" aria-label="SCHOOL ZONE">
        <polygon points="60,8 110,48 94,108 26,108 10,48" fill="${s.bg}" stroke="#111827" stroke-width="4" stroke-linejoin="round"/>
        <circle cx="48" cy="48" r="6" fill="#111827"/>
        <path d="M 48,54 L 48,78 M 48,60 L 38,70 M 48,60 L 58,70 M 48,78 L 40,94 M 48,78 L 56,94" stroke="#111827" stroke-width="4.5" stroke-linecap="round"/>
        <circle cx="72" cy="52" r="5" fill="#111827"/>
        <path d="M 72,58 L 72,80 M 72,62 L 62,72 M 72,62 L 82,72 M 72,80 L 66,94 M 72,80 L 78,94" stroke="#111827" stroke-width="4" stroke-linecap="round"/>
      </svg>`;
    }
    if (kind === "smv") {
      return `<svg viewBox="0 0 120 120" aria-label="SLOW MOVING VEHICLE">
        <polygon points="60,14 110,104 10,104" fill="#dc2626" stroke="#111827" stroke-width="2" stroke-linejoin="round"/>
        <polygon points="60,34 91,92 29,92" fill="#f97316"/>
      </svg>`;
    }
    if (kind === "interstate") {
      return `<svg viewBox="0 0 120 120" aria-label="INTERSTATE">
        <path d="M 16,20 Q 60,10 104,20 Q 108,82 60,110 Q 12,82 16,20 Z" fill="#1d4ed8" stroke="#ffffff" stroke-width="4"/>
        <path d="M 16,20 Q 60,10 104,20 L 103,40 L 17,40 Z" fill="#dc2626"/>
        <text x="60" y="34" text-anchor="middle" fill="#ffffff" font-size="11" font-weight="900">INTERSTATE</text>
        <text x="60" y="84" text-anchor="middle" fill="#ffffff" font-size="38" font-weight="900">${esc(s.num || "70")}</text>
      </svg>`;
    }
    // Diamond signs (yellow warning / orange work)
    let inner = "";
    const ic = s.icon || "";
    if (s.lines) {
      inner = `<text x="60" y="48" text-anchor="middle" fill="${s.fg}" font-size="14" font-weight="900">${esc(s.lines[0])}</text>
               <text x="60" y="66" text-anchor="middle" fill="${s.fg}" font-size="14" font-weight="900">${esc(s.lines[1])}</text>
               <text x="60" y="84" text-anchor="middle" fill="${s.fg}" font-size="14" font-weight="900">${esc(s.lines[2] || "")}</text>`;
    } else if (ic === "curve") {
      inner = `<path d="M 52,92 L 52,66 Q 52,52 68,42 L 68,34" fill="none" stroke="${s.fg}" stroke-width="8" stroke-linecap="round"/><polygon points="56,36 68,20 80,36" fill="${s.fg}"/>`;
    } else if (ic === "sharpturn") {
      inner = `<path d="M 46,88 L 46,48 L 76,48" fill="none" stroke="${s.fg}" stroke-width="9" stroke-linejoin="round"/><polygon points="72,35 90,48 72,61" fill="${s.fg}"/>`;
    } else if (ic === "slippery") {
      inner = `<rect x="44" y="30" width="32" height="18" rx="4" fill="${s.fg}"/><path d="M 50,52 Q 40,66 54,76 Q 66,86 52,96 M 70,52 Q 60,66 74,76 Q 86,86 72,96" fill="none" stroke="${s.fg}" stroke-width="4.5" stroke-linecap="round"/>`;
    } else if (ic === "merge") {
      inner = `<path d="M 60,92 L 60,34 M 42,78 L 60,54" fill="none" stroke="${s.fg}" stroke-width="7" stroke-linecap="round"/><polygon points="49,38 60,22 71,38" fill="${s.fg}"/>`;
    } else if (ic === "divided") {
      inner = `<path d="M 50,90 L 50,65 Q 50,52 60,46 Q 70,52 70,65 L 70,90" fill="${s.fg}"/><path d="M 42,28 L 42,90" stroke="${s.fg}" stroke-width="5"/><path d="M 78,28 L 78,90" stroke="${s.fg}" stroke-width="5"/>`;
    } else if (ic === "twoway") {
      inner = `<path d="M 44,86 L 44,38" stroke="${s.fg}" stroke-width="7"/><polygon points="34,42 44,26 54,42" fill="${s.fg}"/><path d="M 76,34 L 76,82" stroke="${s.fg}" stroke-width="7"/><polygon points="66,78 76,94 86,78" fill="${s.fg}"/>`;
    } else if (ic === "roundabout") {
      inner = `<circle cx="60" cy="60" r="21" fill="none" stroke="${s.fg}" stroke-width="7" stroke-dasharray="28,12"/><polygon points="58,31 72,38 59,46" fill="${s.fg}"/>`;
    } else if (ic === "hill") {
      inner = `<polygon points="28,76 92,92 28,92" fill="${s.fg}"/><rect x="44" y="52" width="30" height="16" transform="rotate(14 58 60)" fill="${s.fg}"/>`;
    } else if (ic === "t_int") {
      inner = `<path d="M 60,90 L 60,42 M 34,42 L 86,42" stroke="${s.fg}" stroke-width="11"/>`;
    } else if (ic === "deer") {
      inner = `<path d="M 40,76 L 56,56 L 78,56 L 86,44 M 56,56 L 46,88 M 74,56 L 84,88 M 80,44 L 84,32 M 80,44 L 90,34" fill="none" stroke="${s.fg}" stroke-width="5" stroke-linecap="round"/>`;
    } else if (ic === "flagger") {
      inner = `<circle cx="60" cy="38" r="7" fill="${s.fg}"/><path d="M 60,46 L 60,76 M 44,56 L 76,56 M 60,76 L 50,94 M 60,76 L 70,94" stroke="${s.fg}" stroke-width="5" stroke-linecap="round"/><rect x="34" y="42" width="12" height="12" fill="${s.fg}"/>`;
    } else if (ic === "ped") {
      inner = `<circle cx="62" cy="36" r="7" fill="${s.fg}"/><path d="M 62,44 L 58,68 M 46,56 L 74,54 M 58,68 L 46,90 M 58,68 L 72,90" stroke="${s.fg}" stroke-width="5.5" stroke-linecap="round"/>`;
    } else {
      inner = `<circle cx="42" cy="70" r="11" fill="none" stroke="${s.fg}" stroke-width="4.5"/><circle cx="78" cy="70" r="11" fill="none" stroke="${s.fg}" stroke-width="4.5"/><path d="M 42,70 L 56,50 L 78,70 M 56,50 L 64,70 L 42,70" fill="none" stroke="${s.fg}" stroke-width="4"/>`;
    }
    return `<svg viewBox="0 0 120 120" aria-label="${esc(sign.en_label)}">
      <polygon points="60,6 114,60 60,114 6,60" fill="${s.bg}" stroke="#111827" stroke-width="4" stroke-linejoin="round"/>
      <polygon points="60,12 108,60 60,108 12,60" fill="none" stroke="#111827" stroke-width="2"/>
      ${inner}
    </svg>`;
  }

  async function init() {
    let jurs, signs, glossary, mutcdQ, stateQ = [];
    try {
      const [rJ, rS, rG, rM] = await Promise.all([
        fetch("../data/jurisdictions.json"),
        fetch("../data/mutcd_signs.json"),
        fetch("../data/bilingual_glossary.json"),
        fetch("../data/questions_mutcd.json"),
      ]);
      [jurs, signs, glossary, mutcdQ] = await Promise.all([rJ.json(), rS.json(), rG.json(), rM.json()]);
      const jur = jurs.find((j) => j.slug === SLUG) || jurs[0];
      if (jur.question_bank && jur.question_bank !== "questions_mutcd.json") {
        const rSQ = await fetch(`../data/${jur.question_bank}`);
        stateQ = await rSQ.json();
      }
      bootUI(jur, jurs, signs, glossary, mutcdQ, stateQ);
    } catch (err) {
      root.innerHTML = `<div class="container" style="padding:40px 20px;"><div class="info-banner pending"><strong>Error cargando la base de datos del estudio:</strong> ${esc(err.message)}. Abre este sitio mediante GitHub Pages o un servidor HTTP local.</div></div>`;
    }
  }

  function bootUI(jur, allJurs, signs, glossary, mutcdQ, stateQ) {
    const isAudited = jur.audit_status === "audited";
    const catLabel = jur.category === "territory" ? "Territorio de EE. UU." : (jur.category === "district" ? "Distrito Federal" : "Estado de EE. UU.");
    const issueTitle = encodeURIComponent(`[Auditoría / Corrección] ${jur.name_es} (${jur.code})`);
    const issueUrl = `https://github.com/RamonRiosJr/manual-del-conductor-espanol/issues/new?template=request-state.md&title=${issueTitle}`;

    // Populate header switcher
    const switcher = document.getElementById("jurSwitcher");
    if (switcher) {
      const sorted = [...allJurs].sort((a, b) => (a.audit_status === b.audit_status ? a.name_es.localeCompare(b.name_es, "es") : (a.audit_status === "audited" ? -1 : 1)));
      switcher.innerHTML = sorted.map((j) => `<option value="${j.slug}" ${j.slug === jur.slug ? "selected" : ""}>${j.audit_status === "audited" ? "✅ " : ""}${esc(j.name_es)} (${j.code})</option>`).join("");
      switcher.addEventListener("change", () => {
        window.location.href = `../${switcher.value}/`;
      });
    }

    const totalAvail = stateQ.length + mutcdQ.length;
    const companionHtml = (jur.companion_links || []).map((lk) => {
      const cls = lk.kind === "official" ? "btn btn-primary" : "btn btn-secondary";
      return `<a class="${cls}" href="${esc(lk.url)}" target="_blank" rel="noopener">${esc(lk.label)}</a>`;
    }).join("");

    root.innerHTML = `
      <header class="hero">
        <div class="container">
          <div class="pill-row">
            <span class="pill">${catLabel} · Código ${esc(jur.code)} · MUTCD / AAMVA</span>
            <span class="audit-badge ${isAudited ? "is-audited" : "is-pending"}">
              ${isAudited ? `✓ Auditado 1-a-1 · Verificado ${esc(jur.last_verified)}` : "⏳ Base Federal MUTCD · Pendiente Auditoría Estatal"}
            </span>
          </div>
          <h1>Manual del Conductor y Simulador de ${esc(jur.name_es)} (${esc(jur.code)})</h1>
          <p class="lead">
            Plataforma gratuita sin anuncios ni registro para estudiar señales viales, vocabulario bilingüe (<code>EN ↔ ES</code>) y reglas de examen de <strong>${esc(jur.agency)}</strong>. ${esc(jur.official_spanish_note)}
          </p>
          <div class="cta-row">
            <button type="button" class="btn btn-gold" data-jump-tab="tab-sim">Iniciar Simulador (${totalAvail} Preguntas)</button>
            <button type="button" class="btn btn-live" data-jump-tab="tab-fc">Practicar Flashcards (${signs.length} Señales)</button>
            ${companionHtml}
          </div>
          <div class="stats-grid">
            <div class="stat-card"><strong>${signs.length} Señales MUTCD</strong><span>Flashcards interactivas 3D EN↔ES</span></div>
            <div class="stat-card"><strong>${totalAvail} Preguntas</strong><span>${stateQ.length ? `${stateQ.length} de ${esc(jur.code)} + ${mutcdQ.length} MUTCD` : `${mutcdQ.length} Federales MUTCD`}</span></div>
            <div class="stat-card"><strong>${jur.exam.passing_pct}% Aprobación</strong><span>Ref. oficial: ${jur.exam.questions} preguntas</span></div>
            <div class="stat-card"><strong>${isAudited ? esc(jur.last_verified) : "En Cola"}</strong><span>Estado de auditoría estatal</span></div>
          </div>
        </div>
      </header>

      <div class="module-nav-wrap">
        <div class="container">
          <div class="tab-bar" role="tablist">
            <button type="button" class="tab-btn" role="tab" aria-selected="true" data-tab="tab-sim">1. Simulador de Examen</button>
            <button type="button" class="tab-btn" role="tab" aria-selected="false" data-tab="tab-fc">2. Flashcards de Señales (${signs.length})</button>
            <button type="button" class="tab-btn" role="tab" aria-selected="false" data-tab="tab-guide">3. Escalera Numérica y Trampas</button>
            <button type="button" class="tab-btn" role="tab" aria-selected="false" data-tab="tab-glossary">4. Glosario Bilingüe (${glossary.length})</button>
            <button type="button" class="tab-btn" role="tab" aria-selected="false" data-tab="tab-audit">5. Auditoría y Fuentes .gov</button>
          </div>
        </div>
      </div>

      <section class="panel-section">
        <div class="container">
          <!-- TAB 1: EXAM SIMULATOR -->
          <div id="tab-sim" class="tab-panel active" role="tabpanel">
            <h2>Simulador de Examen — ${esc(jur.name_es)} (${esc(jur.code)})</h2>
            <p class="section-lead">${esc(jur.exam.note)}</p>
            ${isAudited
              ? `<div class="info-banner audited"><strong>✓ Banco verificado de ${esc(jur.name_es)}:</strong> Incluye <strong>${stateQ.length} preguntas específicas de ${esc(jur.code)}</strong> verificadas contra el manual oficial (<em>${esc(jur.edition)}</em>) más <strong>${mutcdQ.length} preguntas federales MUTCD</strong>.</div>`
              : `<div class="info-banner pending"><strong>ℹ️ Auditoría estatal pendiente para ${esc(jur.name_es)}:</strong> Por ahora el simulador evalúa los <strong>36 estándares federales MUTCD/AAMVA</strong> válidos en los 50 estados y territorios. Consulta <a href="${esc(jur.agency_url)}" target="_blank" rel="noopener">${esc(jur.agency_url)}</a> para límites locales o <a href="${issueUrl}" target="_blank" rel="noopener">prioriza esta auditoría</a>.</div>`
            }
            <div id="simMount" class="sim-box"></div>
          </div>

          <!-- TAB 2: SIGN FLASHCARDS -->
          <div id="tab-fc" class="tab-panel" role="tabpanel">
            <h2>Flashcards de Señales Viales (EN ↔ ES)</h2>
            <p class="section-lead">Toca la tarjeta (o presiona <code>Espacio</code>) para voltearla. Domina los letreros reales en inglés que verás tanto en la carretera como en el examen.</p>
            <div id="fcMount"></div>
          </div>

          <!-- TAB 3: STATE GUIDE, NUMBER LADDER & TRAPS -->
          <div id="tab-guide" class="tab-panel" role="tabpanel">
            <h2>Escalera Numérica y Trampas de ${esc(jur.name_es)}</h2>
            <p class="section-lead">Cifras exactas y reglas donde más fallan los aspirantes.</p>
            <div class="card-grid" style="margin-bottom: 18px;">
              ${(jur.number_ladder || []).map((grp) => `
                <article class="card">
                  <h3>${esc(grp.group)}</h3>
                  ${(grp.items || []).map((it) => `
                    <div class="ladder-row">
                      <span class="ladder-val">${esc(it.val)}</span>
                      <span>${esc(it.desc)}</span>
                    </div>
                  `).join("")}
                </article>
              `).join("")}
            </div>
            <div class="card">
              <h3>⚠️ Puntos Críticos y Trampas Frecuentes en ${esc(jur.name_es)}</h3>
              <ul class="trap-list">
                ${(jur.traps_es || []).map((t) => `<li>${esc(t)}</li>`).join("")}
              </ul>
            </div>
          </div>

          <!-- TAB 4: BILINGUAL GLOSSARY -->
          <div id="tab-glossary" class="tab-panel" role="tabpanel">
            <h2>Puente Bilingüe de Términos del Examen (EN ↔ ES)</h2>
            <p class="section-lead">Aprende el término oficial en inglés junto con su significado real en español cotidiano y sus modismos regionales.</p>
            <div class="search-wrap">
              <input type="search" id="glossarySearch" class="search-input" placeholder="Buscar término (ej. Yield, Shoulder, Curb, TIPIC, OVI, DWAI, Paseo, Blind Spot)..." />
              <span id="glossaryCount" style="font-size:0.86rem; color:var(--subtle);"></span>
            </div>
            <div id="glossaryGrid" class="term-grid"></div>
          </div>

          <!-- TAB 5: AUDIT & OFFICIAL SOURCES -->
          <div id="tab-audit" class="tab-panel" role="tabpanel">
            <h2>Estado de Auditoría, Transparencia Legal y Base RAG</h2>
            <p class="section-lead">Cada jurisdicción mantiene trazabilidad directa hacia su agencia oficial <code>.gov</code> y fecha de última verificación.</p>
            <div class="card-grid">
              <article class="card">
                <h3>Ficha de Auditoría</h3>
                <p><strong>Jurisdicción:</strong> ${esc(jur.name_es)} (${esc(jur.code)})</p>
                <p><strong>Agencia Oficial:</strong> ${esc(jur.agency)}</p>
                <p><strong>Estado:</strong> ${isAudited ? "✅ Auditado 1-a-1 contra manual oficial" : "⏳ Base Federal MUTCD (En cola para auditoría 1-a-1)"}</p>
                <p><strong>Edición de referencia:</strong> ${esc(jur.edition)}</p>
                <p><strong>Última verificación:</strong> ${jur.last_verified ? esc(jur.last_verified) : "Pendiente"}</p>
              </article>
              <article class="card">
                <h3>Enlaces Oficiales y Comunidad</h3>
                <p>Las leyes de tránsito cambian con cada sesión legislativa. Nunca re-publicamos manuales estatales cerrados como sustitutos legales; siempre enlazamos a la fuente oficial.</p>
                <div class="cta-row" style="margin-bottom:0;">
                  <a class="btn btn-primary" href="${esc(jur.agency_url)}" target="_blank" rel="noopener">Abrir Portal Oficial .gov</a>
                  <a class="btn btn-secondary" href="${issueUrl}" target="_blank" rel="noopener">Reportar Cambio / Priorizar Auditoría</a>
                </div>
              </article>
            </div>
          </div>
        </div>
      </section>

      <section class="panel-section" style="border-bottom:none;">
        <div class="container">
          <div class="disclaimer-box">
            <h3>Aviso Legal y Descargo de Responsabilidad / Legal Disclaimer</h3>
            <p><strong>Español:</strong> Recurso educativo comunitario independiente y gratuito sin fines de lucro. No está afiliado ni respaldado por ${esc(jur.agency)}, el Estado/Territorio de ${esc(jur.name_es)}, ni AAMVA. En caso de discrepancia siempre prevalecen el manual oficial vigente (<a href="${esc(jur.agency_url)}" target="_blank" rel="noopener">${esc(jur.agency_url)}</a>) y los estatutos locales. <strong>Prohibida su venta.</strong></p>
            <p><strong>English:</strong> Independent, free, non-commercial educational study tool. Not affiliated with or endorsed by ${esc(jur.agency)} or AAMVA. Official agency handbooks and statutes always govern. <strong>Not for sale.</strong> Contact: <a href="mailto:info@ramonrios.net">info@ramonrios.net</a>.</p>
          </div>
        </div>
      </section>
    `;

    // Wire Module Tabs
    const tabBtns = Array.from(root.querySelectorAll(".tab-btn"));
    const tabPanels = Array.from(root.querySelectorAll(".tab-panel"));
    function activateTab(tabId) {
      tabBtns.forEach((b) => b.setAttribute("aria-selected", b.dataset.tab === tabId ? "true" : "false"));
      tabPanels.forEach((p) => p.classList.toggle("active", p.id === tabId));
    }
    tabBtns.forEach((b) => b.addEventListener("click", () => activateTab(b.dataset.tab)));
    root.querySelectorAll("[data-jump-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activateTab(btn.dataset.jumpTab);
        const target = document.getElementById(btn.dataset.jumpTab);
        if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    });

    initFlashcards(signs, jur.code);
    initSimulator(jur, mutcdQ, stateQ);
    initGlossary(glossary, jur.code);
  }

  function initFlashcards(signs, stateCode) {
    const mount = document.getElementById("fcMount");
    const storeKey = `mc_fc_mastered_v1`;
    let mastered = new Set(JSON.parse(localStorage.getItem(storeKey) || "[]"));
    const cats = ["Todas", ...Array.from(new Set(signs.map((s) => s.category))), "Por repasar"];
    let activeCat = "Todas";
    let deck = [...signs];
    let idx = 0;
    let flipped = false;

    function filteredDeck() {
      if (activeCat === "Todas") return deck;
      if (activeCat === "Por repasar") {
        const rem = deck.filter((s) => !mastered.has(s.id));
        return rem.length ? rem : deck;
      }
      return deck.filter((s) => s.category === activeCat);
    }

    function render() {
      const list = filteredDeck();
      if (idx >= list.length) idx = 0;
      const card = list[idx];
      const isMastered = mastered.has(card.id);

      mount.innerHTML = `
        <div class="fc-toolbar">
          <div class="filter-pills">
            ${cats.map((c) => `<button type="button" class="f-pill ${c === activeCat ? "active" : ""}" data-cat="${esc(c)}">${esc(c)}</button>`).join("")}
          </div>
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
            <span class="pill" style="margin:0;">Dominadas: ${mastered.size} / ${signs.length}</span>
            <button type="button" id="fcShuffleBtn" class="btn btn-secondary" style="padding:7px 12px; font-size:0.82rem;">Mezclar</button>
          </div>
        </div>
        <div class="fc-stage">
          <div>
            <div id="fcCardScene" class="fc-card-scene ${flipped ? "is-flipped" : ""}" tabindex="0" role="button" aria-label="Voltear tarjeta de señal">
              <div class="fc-card-inner">
                <div class="fc-face">
                  <div class="fc-meta">
                    <span>${esc(card.category)} · ${esc(card.code)}</span>
                    <span>Tarjeta ${idx + 1} / ${list.length} ${isMastered ? "· ✓ Dominada" : ""}</span>
                  </div>
                  <div class="fc-svg-wrap">
                    ${renderSignSVG(card)}
                    <div class="fc-en-label">${esc(card.en_label)}</div>
                  </div>
                  <div class="fc-hint">Toca la tarjeta (o presiona Espacio) para ver el significado en español</div>
                </div>
                <div class="fc-face fc-back">
                  <div class="fc-meta">
                    <span>${esc(card.en_label)} · ${esc(card.code)}</span>
                    <span>${isMastered ? "✓ Dominada" : "En estudio"}</span>
                  </div>
                  <div>
                    <h3>${esc(card.es_title)}</h3>
                    <p>${esc(card.es_meaning)}</p>
                    <p style="font-size:0.84rem; color:#93c5fd;"><strong>Regla de forma/color:</strong> ${esc(card.shape_rule)}</p>
                  </div>
                  <div class="fc-tip"><strong>Tip de Examen:</strong> ${esc(card.exam_tip)}</div>
                </div>
              </div>
            </div>
            <div class="fc-controls">
              <div style="display:flex; gap:8px;">
                <button type="button" id="fcPrevBtn" class="btn btn-secondary">← Anterior</button>
                <button type="button" id="fcFlipBtn" class="btn btn-primary">Voltear</button>
                <button type="button" id="fcNextBtn" class="btn btn-secondary">Siguiente →</button>
              </div>
              <div style="display:flex; gap:8px;">
                <button type="button" id="fcToggleMasterBtn" class="btn ${isMastered ? "btn-secondary" : "btn-live"}">
                  ${isMastered ? "Marcar para Repasar" : "✓ Ya me la sé"}
                </button>
              </div>
            </div>
          </div>
          <aside class="fc-side">
            <strong style="color:#ffffff; font-size:0.95rem;">Índice Visual (${list.length})</strong>
            <div style="font-size:0.8rem; color:var(--subtle);">Verde = dominada en este navegador (${esc(stateCode)}).</div>
            <div class="fc-mini-grid">
              ${list.map((s, i) => `
                <button type="button" class="fc-mini-btn ${i === idx ? "active" : ""} ${mastered.has(s.id) ? "mastered" : ""}" data-mini-idx="${i}" title="${esc(s.en_label)}">
                  ${renderSignSVG(s)}
                </button>
              `).join("")}
            </div>
          </aside>
        </div>
      `;

      const scene = document.getElementById("fcCardScene");
      const toggleFlip = () => {
        flipped = !flipped;
        scene.classList.toggle("is-flipped", flipped);
      };
      scene.addEventListener("click", toggleFlip);
      scene.addEventListener("keydown", (e) => {
        if (e.code === "Space" || e.code === "Enter") { e.preventDefault(); toggleFlip(); }
      });
      document.getElementById("fcFlipBtn").addEventListener("click", toggleFlip);
      document.getElementById("fcPrevBtn").addEventListener("click", () => { idx = (idx - 1 + list.length) % list.length; flipped = false; render(); });
      document.getElementById("fcNextBtn").addEventListener("click", () => { idx = (idx + 1) % list.length; flipped = false; render(); });
      document.getElementById("fcToggleMasterBtn").addEventListener("click", () => {
        if (mastered.has(card.id)) mastered.delete(card.id);
        else mastered.add(card.id);
        localStorage.setItem(storeKey, JSON.stringify(Array.from(mastered)));
        if (!isMastered && activeCat !== "Por repasar") {
          idx = (idx + 1) % list.length;
          flipped = false;
        }
        render();
      });
      document.getElementById("fcShuffleBtn").addEventListener("click", () => {
        for (let i = deck.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [deck[i], deck[j]] = [deck[j], deck[i]];
        }
        idx = 0; flipped = false; render();
      });
      mount.querySelectorAll("[data-cat]").forEach((b) => b.addEventListener("click", () => { activeCat = b.dataset.cat; idx = 0; flipped = false; render(); }));
      mount.querySelectorAll("[data-mini-idx]").forEach((b) => b.addEventListener("click", () => { idx = Number(b.dataset.miniIdx); flipped = false; render(); }));
    }
    render();
  }

  function initSimulator(jur, mutcdQ, stateQ) {
    const mount = document.getElementById("simMount");
    const bestKey = `mc_best_${jur.code}`;
    let bestScore = localStorage.getItem(bestKey);

    let scope = stateQ.length ? "mixed" : "mutcd";
    let mode = "practice"; // practice | exam
    let countOpt = "20";
    let sessionQs = [];
    let current = 0;
    let answers = {};
    let finished = false;
    let timerId = null;
    let secondsLeft = 0;

    function shuffle(arr) {
      const a = [...arr];
      for (let i = a.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [a[i], a[j]] = [a[j], a[i]];
      }
      return a;
    }

    function buildPool() {
      let pool = [];
      if (scope === "state" && stateQ.length) pool = [...stateQ];
      else if (scope === "mutcd") pool = [...mutcdQ];
      else pool = [...stateQ, ...mutcdQ];
      pool = shuffle(pool);
      const lim = countOpt === "all" ? pool.length : Math.min(Number(countOpt), pool.length);
      return pool.slice(0, lim);
    }

    function startSession(customPool) {
      if (timerId) { clearInterval(timerId); timerId = null; }
      sessionQs = customPool || buildPool();
      current = 0;
      answers = {};
      finished = false;
      if (mode === "exam") {
        secondsLeft = sessionQs.length * 60;
        timerId = setInterval(() => {
          secondsLeft--;
          const el = document.getElementById("simTimer");
          if (el) el.textContent = formatTime(Math.max(0, secondsLeft));
          if (secondsLeft <= 0) {
            clearInterval(timerId);
            timerId = null;
            finished = true;
            render();
          }
        }, 1000);
      }
      render();
    }

    function formatTime(sec) {
      const m = Math.floor(sec / 60);
      const s = sec % 60;
      return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
    }

    function finishExam() {
      if (timerId) { clearInterval(timerId); timerId = null; }
      finished = true;
      const correct = sessionQs.filter((q, i) => answers[i] === q.ans).length;
      const pct = Math.round((correct / sessionQs.length) * 100);
      if (!bestScore || pct > Number(bestScore)) {
        bestScore = String(pct);
        localStorage.setItem(bestKey, bestScore);
      }
      render();
    }

    function render() {
      const topControls = `
        <div class="sim-config">
          <div class="sim-selects">
            ${stateQ.length ? `
              <select id="simScope" class="sim-select" aria-label="Banco de preguntas">
                <option value="mixed" ${scope === "mixed" ? "selected" : ""}>Completo (${stateQ.length} ${esc(jur.code)} + ${mutcdQ.length} MUTCD)</option>
                <option value="state" ${scope === "state" ? "selected" : ""}>Solo Reglas de ${esc(jur.name_es)} (${stateQ.length})</option>
                <option value="mutcd" ${scope === "mutcd" ? "selected" : ""}>Solo Señales y MUTCD (${mutcdQ.length})</option>
              </select>
            ` : `<span class="pill" style="margin:0;">Banco Federal MUTCD (${mutcdQ.length} Preguntas)</span>`}
            <select id="simMode" class="sim-select" aria-label="Modo de estudio">
              <option value="practice" ${mode === "practice" ? "selected" : ""}>Modo Práctica (Explicación inmediata)</option>
              <option value="exam" ${mode === "exam" ? "selected" : ""}>Modo Examen Real (Cronómetro)</option>
            </select>
            <select id="simCount" class="sim-select" aria-label="Cantidad de preguntas">
              <option value="10" ${countOpt === "10" ? "selected" : ""}>10 preguntas</option>
              <option value="20" ${countOpt === "20" ? "selected" : ""}>20 preguntas</option>
              <option value="all" ${countOpt === "all" ? "selected" : ""}>Todas</option>
            </select>
            <button type="button" id="simRestartBtn" class="btn btn-primary" style="padding:8px 13px; font-size:0.84rem;">Nuevo Intento</button>
          </div>
          <div style="display:flex; gap:10px; align-items:center;">
            ${mode === "exam" && !finished ? `<span id="simTimer" class="pill" style="margin:0;">⏱ ${formatTime(secondsLeft)}</span>` : ""}
            ${bestScore ? `<span class="pill" style="margin:0;">Mejor nota: ${esc(bestScore)}%</span>` : ""}
          </div>
        </div>
      `;

      if (finished) {
        const correct = sessionQs.filter((q, i) => answers[i] === q.ans).length;
        const pct = Math.round((correct / sessionQs.length) * 100);
        const passed = pct >= (jur.exam.passing_pct || 75);
        const missed = sessionQs.map((q, i) => ({ q, i })).filter(({ q, i }) => answers[i] !== q.ans);

        mount.innerHTML = topControls + `
          <div class="sim-results">
            <div class="sim-score-big" style="color:${passed ? "#6ee7b7" : "#fca5a5"};">
              ${passed ? "✓ ¡Aprobado!" : "✗ Aún falta repaso"} — ${correct} / ${sessionQs.length} (${pct}%)
            </div>
            <p style="margin:0 0 14px; color:var(--muted);">
              Meta de referencia para ${esc(jur.name_es)}: <strong>${jur.exam.passing_pct}%</strong>.
            </p>
            <div class="cta-row" style="margin-bottom:14px;">
              <button type="button" id="simRetryAll" class="btn btn-primary">Volver a Presentar</button>
              ${missed.length ? `<button type="button" id="simRetryMissed" class="btn btn-gold">Repasar Solo las ${missed.length} Falladas</button>` : ""}
            </div>
            ${missed.length ? `
              <h3 style="color:#fde68a; margin:10px 0 6px;">Revisión de Preguntas Falladas (${missed.length})</h3>
              ${missed.map(({ q, i }) => `
                <div class="review-item">
                  <div style="font-weight:700; color:#ffffff;">${i + 1}. ${esc(q.q)}</div>
                  <div style="color:#fca5a5;">Tu respuesta: ${answers[i] !== undefined ? esc(q.opts[answers[i]]) : "Sin responder"}</div>
                  <div style="color:#6ee7b7;">Correcta: ${esc(q.opts[q.ans])}</div>
                  <div style="color:var(--muted); margin-top:3px;">${esc(q.explanation)}</div>
                </div>
              `).join("")}
            ` : `<p style="color:#6ee7b7; font-weight:700;">¡Puntaje perfecto 100%! Dominas todas las preguntas de esta sesión.</p>`}
          </div>
        `;
        wireTopControls();
        document.getElementById("simRetryAll").addEventListener("click", () => startSession());
        const rMissed = document.getElementById("simRetryMissed");
        if (rMissed) rMissed.addEventListener("click", () => { mode = "practice"; startSession(missed.map((m) => m.q)); });
        return;
      }

      const q = sessionQs[current];
      const chosen = answers[current];
      const isAnswered = chosen !== undefined;
      const pctDone = Math.round(((current + (isAnswered ? 1 : 0)) / sessionQs.length) * 100);

      mount.innerHTML = topControls + `
        <div class="sim-progress-bar"><div class="sim-progress-fill" style="width:${pctDone}%"></div></div>
        <div class="sim-q-card">
          <div class="sim-q-meta">
            <span>${esc(q.topic)} · Ancla EN: ${esc(q.en_anchor)}</span>
            <span>Pregunta ${current + 1} de ${sessionQs.length}</span>
          </div>
          <p class="sim-q-text">${esc(q.q)}</p>
          <div class="sim-opts">
            ${q.opts.map((opt, oIdx) => {
              let cls = "sim-opt";
              if (mode === "practice" && isAnswered) {
                if (oIdx === q.ans) cls += " correct";
                else if (oIdx === chosen) cls += " wrong";
              } else if (mode === "exam" && oIdx === chosen) {
                cls += " selected";
              }
              const disabled = mode === "practice" && isAnswered ? "disabled" : "";
              return `<button type="button" class="${cls}" data-opt-idx="${oIdx}" ${disabled}>${esc(opt)}</button>`;
            }).join("")}
          </div>
          ${mode === "practice" && isAnswered ? `
            <div class="sim-exp">
              <strong style="color:${chosen === q.ans ? "#6ee7b7" : "#fca5a5"};">
                ${chosen === q.ans ? "✓ ¡Correcto!" : "✗ Respuesta incorrecta."}
              </strong> ${esc(q.explanation)}
            </div>
          ` : ""}
          <div class="sim-nav">
            <button type="button" id="simPrevBtn" class="btn btn-secondary" ${current === 0 ? "disabled" : ""}>← Anterior</button>
            <div style="display:flex; gap:8px;">
              ${current < sessionQs.length - 1
                ? `<button type="button" id="simNextBtn" class="btn btn-primary">Siguiente →</button>`
                : `<button type="button" id="simFinishBtn" class="btn btn-live">Calificar Examen ✓</button>`
              }
              ${Object.keys(answers).length === sessionQs.length && current < sessionQs.length - 1
                ? `<button type="button" id="simFinishEarlyBtn" class="btn btn-gold">Ver Resultados</button>` : ""
              }
            </div>
          </div>
        </div>
      `;

      wireTopControls();
      mount.querySelectorAll("[data-opt-idx]").forEach((btn) => {
        btn.addEventListener("click", () => {
          answers[current] = Number(btn.dataset.optIdx);
          render();
        });
      });
      const prevBtn = document.getElementById("simPrevBtn");
      if (prevBtn) prevBtn.addEventListener("click", () => { if (current > 0) { current--; render(); } });
      const nextBtn = document.getElementById("simNextBtn");
      if (nextBtn) nextBtn.addEventListener("click", () => { if (current < sessionQs.length - 1) { current++; render(); } });
      const finBtn = document.getElementById("simFinishBtn");
      if (finBtn) finBtn.addEventListener("click", finishExam);
      const finEarly = document.getElementById("simFinishEarlyBtn");
      if (finEarly) finEarly.addEventListener("click", finishExam);
    }

    function wireTopControls() {
      const sEl = document.getElementById("simScope");
      if (sEl) sEl.addEventListener("change", () => { scope = sEl.value; startSession(); });
      const mEl = document.getElementById("simMode");
      if (mEl) mEl.addEventListener("change", () => { mode = mEl.value; startSession(); });
      const cEl = document.getElementById("simCount");
      if (cEl) cEl.addEventListener("change", () => { countOpt = cEl.value; startSession(); });
      const rEl = document.getElementById("simRestartBtn");
      if (rEl) rEl.addEventListener("click", () => startSession());
    }

    startSession();
  }

  function initGlossary(glossary, stateCode) {
    const grid = document.getElementById("glossaryGrid");
    const input = document.getElementById("glossarySearch");
    const count = document.getElementById("glossaryCount");
    const ordered = [...glossary].sort((a, b) => {
      const aMatch = a.scope === stateCode ? 0 : (a.scope === "ALL" ? 1 : 2);
      const bMatch = b.scope === stateCode ? 0 : (b.scope === "ALL" ? 1 : 2);
      return aMatch - bMatch;
    });

    function draw() {
      const q = (input.value || "").trim().toLowerCase();
      let shown = 0;
      grid.innerHTML = ordered.map((g) => {
        const hay = `${g.en} ${g.es} ${g.scope} ${g.tip}`.toLowerCase();
        const ok = !q || hay.includes(q);
        if (ok) shown++;
        const scopeBadge = g.scope === "ALL" ? "EE. UU. General" : `Específico ${g.scope}`;
        return `
          <div class="term-card ${ok ? "" : "hidden"}">
            <div class="term-en">${esc(g.en)} · ${esc(scopeBadge)}</div>
            <div class="term-es">${esc(g.es)}</div>
            <p class="term-tip">${esc(g.tip)}</p>
          </div>
        `;
      }).join("");
      count.textContent = `Mostrando ${shown} de ${ordered.length} términos`;
    }
    input.addEventListener("input", draw);
    draw();
  }

  init();
})();
