const POS_WORDS = new Set([
  "avanço", "avanços", "crescimento", "recorde", "sucesso", "vitória", "melhora",
  "melhoria", "alívio", "otimismo", "esperança", "conquista", "inovação", "estável",
  "estabilidade", "acordo", "aprova", "aprovado", "benefício", "benefícios", "forte",
  "alta", "recuperação", "salto", "impulso", "promissor", "seguro", "segurança",
  "eficiente", "histórico", "supera", "superou", "cresce", "lidera", "apoio",
  "proteção", "sustentável", "transparente", "justo", "solução", "soluções"
]);

const NEG_WORDS = new Set([
  "crise", "queda", "colapso", "risco", "riscos", "alerta", "medo", "tensão",
  "conflito", "ataque", "perda", "perdas", "prejuízo", "fracasso", "atraso",
  "pressiona", "pressão", "grave", "graves", "crítico", "crítica", "despenca",
  "inflação", "corte", "cortes", "ameaça", "ameaças", "escândalo", "impasse",
  "protesto", "protestos", "violência", "insegurança", "falha", "falhas",
  "desemprego", "dívida", "rombo", "pior", "piora", "bloqueio", "sanção",
  "polêmica", "acusação", "investiga", "investigação", "alarma", "choque"
]);

const INT_WORDS = new Set([
  "muito", "extremo", "extrema", "extremamente", "total", "totalmente",
  "absoluto", "absoluta", "urgente", "urgência", "inédito", "inédita",
  "drástico", "drástica", "severo", "severa", "massivo", "massiva",
  "dispara", "explode", "disparada", "brutal", "enorme", "gigante", "imediato", "alarmante"
]);

const ALARM_WORDS = new Set([
  "urgente", "alerta", "colapso", "choque", "dispara", "despenca", "explode",
  "guerra", "emergência", "ameaça", "crítico", "crítica", "pânico", "caos",
  "rombo", "escândalo", "bomba", "ultimato", "catástrofe", "tragédia"
]);

const STOPWORDS = new Set([
  "a", "o", "as", "os", "um", "uma", "de", "do", "da", "dos", "das", "em", "no", "na",
  "por", "para", "com", "sem", "sobre", "entre", "e", "ou", "mas", "que", "se", "como"
]);

function escapeHtml(str) {
  return str
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function highlightText(title, triggers) {
  const triggerMap = new Map(triggers.map(t => [t.word.toLowerCase(), t.type]));
  return title.split(/(\s+)/).map(chunk => {
    const clean = chunk.toLowerCase().replace(/[^a-zàâãéèêíìîóòôõúùûç]/gi, "");
    if (triggerMap.has(clean)) {
      const kind = triggerMap.get(clean);
      return `<span class="hl hl-${kind}">${escapeHtml(chunk)}</span>`;
    }
    return escapeHtml(chunk);
  }).join("");
}

function renderSide(item, sideLabel) {
  const a = item.analysis;
  const highlighted = highlightText(item.title, a.triggers || []);
  const pills = (a.triggers || []).map(
    t => `<span class="pill hl-${t.type}">${escapeHtml(t.word)} (${t.type})</span>`
  ).join("");

  return `
    <article class="side-card">
      <div class="side-source">
        <span>${escapeHtml(sideLabel)} // ${escapeHtml(item.source)}</span>
        <span>${escapeHtml(a.label)}</span>
      </div>
      <p class="headline-text">${highlighted}</p>
      <div class="meter">
        <div class="meter-top">
          <span>TEMPERATURA EMOCIONAL</span>
          <strong>${a.temperature}/100</strong>
        </div>
        <div class="bar-track">
          <div class="bar-fill bar-temp" style="width:${a.temperature}%"></div>
        </div>
      </div>
      <div class="pill-row">
        <span class="pill">SENTIMENTO: ${a.sentiment >= 0 ? "+" : ""}${a.sentiment}</span>
        ${pills || '<span class="pill">SEM GATILHOS FORTES</span>'}
      </div>
    </article>
  `;
}

function renderCase(c) {
  const view = document.getElementById("dossier-view");
  const m = c.metrics;
  const shared = m.shared_terms.length
    ? m.shared_terms.map(t => `<span class="pill">${escapeHtml(t)}</span>`).join("")
    : `<span class="muted">Nenhum termo exato compartilhado</span>`;

  view.innerHTML = `
    <section class="dossier-card">
      <div class="case-header">
        <div>
          <span class="case-id">${escapeHtml(c.id)} // ${escapeHtml(c.category)}</span>
          <h2 class="case-title">${escapeHtml(c.topic)}</h2>
        </div>
      </div>
      <p class="case-summary">${escapeHtml(c.summary)}</p>

      <div class="metrics-row">
        <div class="meter">
          <div class="meter-top">
            <span>CONVERGÊNCIA TEMÁTICA</span>
            <strong>${m.convergence}%</strong>
          </div>
          <div class="bar-track">
            <div class="bar-fill bar-conv" style="width:${m.convergence}%"></div>
          </div>
        </div>
        <div class="meter">
          <div class="meter-top">
            <span>DIVERGÊNCIA DE ENQUADRAMENTO</span>
            <strong>${m.divergence}%</strong>
          </div>
          <div class="bar-track">
            <div class="bar-fill bar-div" style="width:${m.divergence}%"></div>
          </div>
        </div>
        <div class="meter">
          <div class="meter-top">
            <span>DELTA DE TEMPERATURA</span>
            <strong>${m.temperature_delta} pts</strong>
          </div>
          <div class="bar-track">
            <div class="bar-fill bar-temp" style="width:${Math.min(100, m.temperature_delta)}%"></div>
          </div>
        </div>
      </div>

      <div class="compare-grid">
        ${renderSide(c.left, "EIXO A")}
        ${renderSide(c.right, "EIXO B")}
      </div>

      <div class="terms-box">
        <div><span class="muted">TERMOS EM COMUM:</span> <div class="pill-row" style="margin-top:6px;">${shared}</div></div>
      </div>
    </section>
  `;
}

function analyzeLocal(text) {
  const tokens = (text.toLowerCase().match(/[a-záàâãéèêíìîóòôõúùûç]{2,}/g) || []);
  let pos = 0, neg = 0, intl = 0, alarm = 0;
  const triggers = [];
  const seen = new Set();

  for (const t of tokens) {
    let type = null;
    if (ALARM_WORDS.has(t)) { alarm++; type = "alarme"; }
    else if (INT_WORDS.has(t)) { intl++; type = "intensificador"; }
    else if (NEG_WORDS.has(t)) { neg++; type = "negativo"; }
    else if (POS_WORDS.has(t)) { pos++; type = "positivo"; }
    if (type && !seen.has(t)) {
      seen.add(t);
      triggers.push({ word: t, type });
    }
  }

  const totalPol = pos + neg;
  let sentiment = totalPol ? (pos - neg) / totalPol : 0;
  sentiment = Math.round(sentiment * 100) / 100;
  const punct = (text.match(/!/g) || []).length * 14 + (text.match(/\?/g) || []).length * 8;
  const temp = Math.max(5, Math.min(100, Math.round(Math.abs(sentiment) * 42 + intl * 12 + alarm * 18 + totalPol * 6 + punct)));

  let label = "DESCRITIVO / NEUTRO";
  if (sentiment >= 0.25) label = "OTIMISTA / POSITIVO";
  else if (sentiment <= -0.25) label = "CRÍTICO / ALERTA";
  else if (temp >= 60) label = "CARREGADO / TENSO";

  return { sentiment, temperature: temp, label, triggers };
}

function compareLocal() {
  const textA = document.getElementById("input-a").value.trim();
  const textB = document.getElementById("input-b").value.trim();
  if (!textA || !textB) return;

  const left = { source: "Entrada A", title: textA, analysis: analyzeLocal(textA) };
  const right = { source: "Entrada B", title: textB, analysis: analyzeLocal(textB) };
  const tempDelta = Math.abs(left.analysis.temperature - right.analysis.temperature);
  const sentDelta = Math.abs(left.analysis.sentiment - right.analysis.sentiment);
  const divergence = Math.min(100, Math.round((sentDelta / 2) * 65 + (tempDelta / 100) * 35));

  document.getElementById("sandbox-output").innerHTML = `
    <div class="meter" style="margin-bottom:12px;">
      <div class="meter-top">
        <span>DIVERGÊNCIA DETECTADA</span>
        <strong>${divergence}% (Δ ${tempDelta} pts)</strong>
      </div>
      <div class="bar-track">
        <div class="bar-fill bar-div" style="width:${divergence}%"></div>
      </div>
    </div>
    <div class="compare-grid">
      ${renderSide(left, "A")}
      ${renderSide(right, "B")}
    </div>
  `;
}

async function init() {
  try {
    const res = await fetch("./data/dossier.json");
    const data = await res.json();

    document.getElementById("mode-badge").textContent = data.mode === "LIVE_RSS" ? "RSS AO VIVO" : "DEMO CURADA";
    document.getElementById("updated-at").textContent = (data.generated_at || "").slice(0, 10);
    document.getElementById("stat-headlines").textContent = data.stats.total_headlines;
    document.getElementById("stat-cases").textContent = data.stats.total_cases;
    document.getElementById("stat-temp").textContent = `${data.stats.avg_temperature}/100`;
    document.getElementById("stat-sources").textContent = data.stats.total_sources;

    const tabsEl = document.getElementById("case-tabs");
    data.cases.forEach((c, i) => {
      const btn = document.createElement("button");
      btn.className = "case-tab" + (i === 0 ? " active" : "");
      btn.textContent = `${c.id} · ${c.category}`;
      btn.addEventListener("click", () => {
        document.querySelectorAll(".case-tab").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        renderCase(c);
      });
      tabsEl.appendChild(btn);
    });

    if (data.cases.length) {
      renderCase(data.cases[0]);
    }
  } catch (err) {
    document.getElementById("dossier-view").innerHTML =
      '<p class="muted">Não foi possível carregar docs/data/dossier.json. Sirva a pasta docs/ com um servidor local (ex: python -m http.server).</p>';
  }

  document.getElementById("btn-compare").addEventListener("click", compareLocal);
  compareLocal();
}

init();
