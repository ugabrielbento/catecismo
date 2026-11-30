const STOP = new Set(
  ("a o as os um uma uns umas de do da dos das em no na nos nas por para que qual quais e ou se " +
    "como quando onde porque com sem sobre ao aos seu sua seus suas eu voce ele ela isso isto " +
    "aquilo me te lhe mais muito ja nao sim ser sao foi era tem ter ha pode posso devo queria " +
    "quero saber dizer explicar significa").split(" ")
);

const fold = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
const normalize = (s) => fold(s).replace(/[^a-z0-9]+/g, " ").trim();

let index = null;
let temas = [];
const byN = new Map();
const refsByN = new Map();
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("resultados");
const form = document.getElementById("ask");
const input = document.getElementById("q");
const button = form.querySelector("button");

/* O latim vive em latim.json e só é baixado quando alguém abre o primeiro
   bloco "Texto original em latim". Economiza ~1,2 MB no carregamento. */
let latimPromise = null;
let latimCache = {};
function carregarLatim() {
  if (!latimPromise) {
    latimPromise = fetch("data/latim.json")
      .then((r) => {
        if (!r.ok) throw new Error(`latim.json: HTTP ${r.status}`);
        return r.json();
      })
      .then((m) => (latimCache = m || {}))
      .catch(() => ({}));
  }
  return latimPromise;
}

/* ===== Tema claro / escuro ===== */
const botaoTema = document.getElementById("tema");
const raiz = document.documentElement;

function aplicarTema(escuro) {
  raiz.dataset.tema = escuro ? "escuro" : "claro";
  botaoTema.setAttribute("aria-pressed", String(escuro));
  botaoTema.setAttribute("aria-label", escuro ? "Ativar modo claro" : "Ativar modo escuro");
}

const prefereEscuro = matchMedia("(prefers-color-scheme: dark)").matches;
const guardado = localStorage.getItem("catecismo-tema");
aplicarTema(guardado ? guardado === "escuro" : prefereEscuro);

botaoTema.addEventListener("click", () => {
  const escuro = raiz.dataset.tema !== "escuro";
  aplicarTema(escuro);
  localStorage.setItem("catecismo-tema", escuro ? "escuro" : "claro");
});

function lev(a, b) {
  const prev = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    let diag = prev[0];
    prev[0] = i;
    for (let j = 1; j <= b.length; j++) {
      const tmp = prev[j];
      prev[j] = Math.min(prev[j] + 1, prev[j - 1] + 1, diag + (a[i - 1] === b[j - 1] ? 0 : 1));
      diag = tmp;
    }
  }
  return prev[b.length];
}

// Crude Portuguese stemmer: enough to treat singular and plural as equal.
function stem(w) {
  if (w.length > 4 && w.endsWith("oes")) return `${w.slice(0, -3)}ao`;
  if (w.length > 4 && w.endsWith("ais")) return `${w.slice(0, -3)}al`;
  if (w.length > 4 && w.endsWith("eis")) return `${w.slice(0, -3)}el`;
  if (w.length > 3 && w.endsWith("s")) return w.slice(0, -1);
  return w;
}

// Maps popular words, slang and typos to a theme from data/temas.json.
function matchTema(query) {
  const q = ` ${normalize(query)} `;
  const tokens = q.trim().split(" ").map(stem);
  let best = null;
  for (const tema of temas) {
    for (const palavra of tema.palavras || []) {
      const kw = normalize(palavra);
      let score = 0;
      if (kw.includes(" ")) {
        if (q.includes(` ${kw} `)) score = 3; // whole expression
      } else {
        const k = stem(kw);
        if (tokens.includes(k)) {
          score = 2; // word, singular or plural
        } else if (k.length >= 5) {
          const max = k.length >= 10 ? 2 : 1; // typo tolerance
          if (tokens.some((t) => Math.abs(t.length - k.length) <= max && lev(t, k) <= max)) score = 1;
        }
      }
      if (score > (best ? best.score : 0)) best = { tema, score };
    }
  }
  return best ? best.tema : null;
}

// Only http(s) leaves the site: data files are editable by hand.
const safeHref = (url) => (typeof url === "string" && url.startsWith("https://") ? url : null);

// Scroll reveal: só observa quando o usuário não pediu movimento reduzido.
const motionOK = matchMedia("(prefers-reduced-motion: no-preference)").matches;
const io = motionOK && "IntersectionObserver" in window
  ? new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) {
            e.target.classList.add("in");
            io.unobserve(e.target);
          }
        }
      },
      { rootMargin: "0px 0px -6% 0px", threshold: 0.08 }
    )
  : null;

function observe(el) {
  if (!io) {
    el.classList.add("in");
    return;
  }
  el.classList.add("reveal");
  io.observe(el);
}

/* Um card que já nasce dentro do viewport nunca recebe a interseção
   inicial, porque o observer só reporta mudanças. Depois do layout,
   revelamos tudo que está dentro de uma tela e meia — o resto aparece
   ao rolar. */
function revelarVisiveis() {
  const limite = window.innerHeight * 1.5;
  for (const el of resultsEl.querySelectorAll(".reveal:not(.in)")) {
    if (el.getBoundingClientRect().top < limite) el.classList.add("in");
  }
}

function article(d) {
  const art = document.createElement("article");

  // Grade editorial: o número fica na coluna de margem, o texto no corpo.
  const head = document.createElement("div");
  head.className = "ref";
  const num = document.createElement("span");
  num.className = "ref__num";
  num.textContent = `§ ${d.n}`;
  const pt = document.createElement("p");
  pt.className = "ref__text";
  pt.textContent = d.pt;
  head.append(num, pt);

  const det = document.createElement("details");
  const sum = document.createElement("summary");
  sum.textContent = "Texto original em latim";
  const wrap = document.createElement("div");
  wrap.className = "la-wrap";
  const inner = document.createElement("div");
  inner.className = "la-inner";
  const la = document.createElement("p");
  la.className = "la";
  la.lang = "la";
  la.dataset.n = String(d.n);
  la.textContent = latimCache[String(d.n)] || "";
  inner.append(la);
  wrap.append(inner);
  det.append(sum, wrap);

  // O texto latino chega sob demanda, na primeira abertura.
  det.addEventListener("toggle", async () => {
    if (!det.open || la.textContent) return;
    const mapa = await carregarLatim();
    la.textContent = mapa[String(d.n)] || "—";
  });

  const links = document.createElement("p");
  links.className = "links";

  const vatican = safeHref(`https://www.vatican.va/archive/catechism_lt/${d.page}`);
  if (vatican) {
    const a = document.createElement("a");
    a.href = vatican;
    a.target = "_blank";
    a.rel = "noopener";
    a.textContent = "Ver no Vaticano";
    links.append(a);
  }

  const refs = (refsByN.get(d.n) || []).filter((r) => safeHref(r[1]));
  if (refs.length) {
    const wrap = document.createElement("span");
    wrap.className = "refs";
    wrap.append(document.createTextNode("Ler na Bíblia: "));
    refs.forEach((r, i) => {
      const b = document.createElement("a");
      b.href = r[1];
      b.target = "_blank";
      b.rel = "noopener";
      b.textContent = r[0];
      wrap.append(b);
      if (i < refs.length - 1) wrap.append(document.createTextNode(" · "));
    });
    links.append(wrap);
  }

  art.append(head, det, links);
  return art;
}

async function init() {
  button.disabled = true;
  try {
    const get = (name) =>
      fetch(name).then((r) => {
        if (!r.ok) throw new Error(`${name}: HTTP ${r.status}`);
        return r.json();
      });
    const [data, temasData, refsData] = await Promise.all([
      get("data/ccc.json"),
      get("data/temas.json").catch(() => []),
      get("data/refs.json").catch(() => ({})),
    ]);
    temas = Array.isArray(temasData) ? temasData.filter((t) => t && t.tema) : [];
    for (const d of data) byN.set(d.n, d);
    for (const [n, list] of Object.entries(refsData)) {
      if (Array.isArray(list)) refsByN.set(Number(n), list);
    }
    index = new MiniSearch({
      fields: ["pt"],
      idField: "n",
      processTerm: (t) => {
        const f = fold(t);
        return STOP.has(f) || f.length < 2 ? null : f;
      },
      searchOptions: { prefix: true, fuzzy: 0.2 },
    });
    index.addAll(data);
    statusEl.textContent = "";
  } catch {
    statusEl.textContent = "Não foi possível carregar o Catecismo. Verifique a conexão e recarregue a página.";
  } finally {
    button.disabled = false;
  }
}

function render(question) {
  if (!index) {
    statusEl.textContent = "Ainda carregando o Catecismo, um instante…";
    return;
  }
  const tema = matchTema(question);
  // With a theme, only exact matches: fuzzy would add unrelated paragraphs
  // (e.g. "viado" ~ "vindo"). Without a theme, keep typo tolerance.
  const hits = index.search(question, tema ? { fuzzy: false } : undefined).slice(0, 5);
  const numeros = tema && Array.isArray(tema.paragrafos) ? tema.paragrafos : [];
  const inTema = new Set(numeros);
  const rest = hits.filter((hit) => !inTema.has(hit.id));
  resultsEl.replaceChildren();

  if (tema && numeros.length) {
    const box = document.createElement("section");
    box.className = "bloco tema";

    const rotulo = document.createElement("h2");
    rotulo.className = "rotulo";
    rotulo.textContent = `Sobre ${tema.tema}`;
    box.append(rotulo);

    const conteudo = document.createElement("div");
    conteudo.className = "conteudo";

    if (tema.aviso) {
      const alerta = document.createElement("p");
      alerta.className = "aviso";
      alerta.setAttribute("role", "note");
      alerta.textContent = tema.aviso;
      conteudo.append(alerta);
    }

    for (const n of numeros) {
      const d = byN.get(n);
      if (d) conteudo.append(article(d));
    }
    box.append(conteudo);
    resultsEl.append(box);
  }

  if (rest.length) {
    const sub = document.createElement("section");
    sub.className = "bloco outros";
    const rotulo = document.createElement("h2");
    rotulo.className = "rotulo";
    rotulo.textContent = "Outros parágrafos relacionados";
    sub.append(rotulo);
    const conteudo = document.createElement("div");
    conteudo.className = "conteudo";
    for (const hit of rest) conteudo.append(article(byN.get(hit.id)));
    sub.append(conteudo);
    resultsEl.append(sub);
  }

  // Stagger the entrance; capped so a long list does not crawl.
  const cards = [...resultsEl.querySelectorAll("article")];
  cards.forEach((el, i) => {
    el.style.setProperty("--i", String(Math.min(i, 5)));
    observe(el);
  });
  // Depois do layout, revela o que já está na tela.
  requestAnimationFrame(() => requestAnimationFrame(revelarVisiveis));

  const first = resultsEl.querySelector("article .ref__num");
  const quantos = resultsEl.querySelectorAll("article").length;

  if (quantos && tema && numeros.length) {
    statusEl.textContent = `${quantos} parágrafos sobre ${tema.tema}, começando em ${first.textContent}.`;
  } else if (quantos) {
    statusEl.textContent =
      quantos === 1
        ? `1 parágrafo encontrado: ${first.textContent}.`
        : `${quantos} parágrafos encontrados, começando em ${first.textContent}.`;
  } else {
    statusEl.textContent =
      "Não encontrei parágrafos para essa pergunta. Tente outras palavras (ex.: batismo, eucaristia, perdão).";
  }

  // Leva o resultado à vista: a busca foi acionada, o usuário quer a resposta.
  if (quantos) {
    const topo = statusEl.getBoundingClientRect().top;
    if (topo < 0 || topo > window.innerHeight * 0.6) {
      statusEl.scrollIntoView({ block: "start", behavior: motionOK ? "smooth" : "auto" });
    }
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const q = input.value.trim();
  if (q) render(q);
});

// Chip de categoria: mesma busca, sem digitar.
document.querySelectorAll(".chips button").forEach((b) => {
  b.addEventListener("click", () => {
    input.value = b.dataset.tema;
    render(b.dataset.tema);
  });
});

// Chegou de um link com ?q=... (a timeline dos papas usa isto). Roda depois de
// init(), porque render() desiste se o índice ainda não carregou.
const inicial = new URLSearchParams(location.search).get("q");
if (inicial && inicial.trim()) {
  const termo = inicial.trim();
  input.value = termo;
  const buscarInicial = () => render(termo);
  if (index) buscarInicial();
  else {
    const espera = setInterval(() => {
      if (index) {
        clearInterval(espera);
        buscarInicial();
      }
    }, 120);
    setTimeout(() => clearInterval(espera), 20000);
  }
}

// Botão de lupa do cabeçalho: leva o foco ao campo.
document.getElementById("abrir-busca")?.addEventListener("click", () => {
  input.focus();
  input.scrollIntoView({ block: "center", behavior: motionOK ? "smooth" : "auto" });
});

// Barra de progresso de leitura (leve, em transform).
const barra = document.getElementById("progresso-barra");
let ticking = false;
function scrollProgress() {
  const total = document.documentElement.scrollHeight - window.innerHeight;
  const p = total > 0 ? Math.min(1, Math.max(0, window.scrollY / total)) : 0;
  barra.style.transform = `scaleX(${p})`;
  ticking = false;
}
if (motionOK) {
  window.addEventListener("scroll", () => {
    if (!ticking) {
      ticking = true;
      requestAnimationFrame(scrollProgress);
    }
  }, { passive: true });
}

init();
