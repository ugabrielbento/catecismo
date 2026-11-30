/* Lista dos papas: monta a tabela a partir de data/papas.json
   (gerado por pipeline/papas.py). Nada de dado do Vaticano entra como HTML. */

const raiz = document.documentElement;
const botaoTema = document.getElementById("tema");

function aplicarTema(escuro) {
  raiz.dataset.tema = escuro ? "escuro" : "claro";
  botaoTema.setAttribute("aria-pressed", String(escuro));
  botaoTema.setAttribute("aria-label", escuro ? "Ativar modo claro" : "Ativar modo escuro");
}

const guardado = localStorage.getItem("catecismo-tema");
aplicarTema(guardado ? guardado === "escuro" : matchMedia("(prefers-color-scheme: dark)").matches);

botaoTema.addEventListener("click", () => {
  const escuro = raiz.dataset.tema !== "escuro";
  aplicarTema(escuro);
  localStorage.setItem("catecismo-tema", escuro ? "escuro" : "claro");
});

const corpo = document.getElementById("papas-corpo");
const statusEl = document.getElementById("papas-status");

// "maio de 2025" (papa em exercício) ou "em curso" quando o fim está vazio.
const EM_CURSO = "em curso";

function celula(texto, classe) {
  const td = document.createElement("td");
  td.textContent = texto || "—";
  if (classe) td.className = classe;
  return td;
}

// Naturalidade em duas linhas: cidade (do Vaticano) e país (derivado no pipeline).
function celulaLocal(p) {
  const td = document.createElement("td");
  td.className = "papas__local";

  const cidade = document.createElement("span");
  cidade.textContent = p.cidade || "—";
  td.append(cidade);

  const pais = document.createElement("span");
  pais.className = "papas__pais";
  pais.textContent = p.pais || "—";
  td.append(pais);

  return td;
}

const SETA =
  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">' +
  '<path d="M8 16L16 8M9.5 8H16v6.5"/></svg>';

function linha(p) {
  const tr = document.createElement("tr");
  tr.append(celula(String(p.n), "papas__n"));

  const retrato = document.createElement("td");
  retrato.className = "papas__retrato";
  const img = document.createElement("img");
  // Miniatura de 128 px (pipeline/thumbs.py): os originais somam 35 MB.
  img.src = p.img.replace(/^(.*\/)([^/]+)\.\w+$/i, "$1thumbs/$2.webp");
  img.alt = "Retrato de " + p.nome;
  img.width = 44;
  img.height = 44;
  img.loading = "lazy";
  img.decoding = "async";
  img.addEventListener("error", () => {
    if (!img.dataset.original) {
      img.dataset.original = "1";
      img.src = p.img;
    }
  });
  retrato.append(img);
  tr.append(retrato);

  const nome = document.createElement("td");
  nome.className = "papas__nome";
  const link = document.createElement("a");
  link.href = p.url;
  link.target = "_blank";
  link.rel = "noopener";
  link.textContent = p.nome;
  link.insertAdjacentHTML("beforeend", SETA);
  nome.append(link);
  tr.append(nome);

  tr.append(
    celula(p.inicio || "—", "papas__data"),
    celula(p.fim || EM_CURSO, "papas__data"),
    celula(p.nascimento, "papas__nasc"),
    celulaLocal(p),
    celula(p.seculo, "papas__sec")
  );
  return tr;
}

fetch("data/papas.json")
  .then((r) => {
    if (!r.ok) throw new Error("papas.json: HTTP " + r.status);
    return r.json();
  })
  .then((dados) => {
    // Mais recente primeiro, igual à timeline.
    const papas = dados.slice().reverse();
    const paginacao = document.getElementById("papas-paginas");
    const contagem = document.getElementById("papas-contagem");
    const total = document.getElementById("timeline-total");
    if (total) total.textContent = String(papas.length);

    // Paginação: só a página visível entra no DOM, o resto nunca é criado.
    // 25 linhas = 25 <tr> e 25 retratos em vez de 267 de cada.
    const POR_PAGINA = 25;
    const paginas = Math.ceil(papas.length / POR_PAGINA);
    let atual = 1;

    function desenhar() {
      const inicio = (atual - 1) * POR_PAGINA;
      corpo.replaceChildren(...papas.slice(inicio, inicio + POR_PAGINA).map(linha));
      if (contagem) {
        contagem.textContent =
          "Página " + atual + " de " + paginas +
          " · papas " + (inicio + 1) + "–" + Math.min(inicio + POR_PAGINA, papas.length);
      }
      for (const b of paginacao.querySelectorAll("[data-pagina]")) {
        b.disabled = b.dataset.pagina === "anterior" ? atual === 1 : atual === paginas;
      }
    }

    paginacao.hidden = false;
    paginacao.addEventListener("click", (e) => {
      const b = e.target.closest("[data-pagina]");
      if (!b || b.disabled) return;
      atual += b.dataset.pagina === "proximo" ? 1 : -1;
      desenhar();
      // Mantém a lista à vista ao trocar de página.
      document.querySelector(".papas-lista-titulo")?.scrollIntoView({ block: "start" });
    });
    desenhar();

    statusEl.textContent =
      papas.length + " papas, de " + papas[0].nome + " a " + papas[papas.length - 1].nome + ".";
  })
  .catch((erro) => {
    statusEl.textContent = "Não foi possível carregar a lista de papas.";
    console.error(erro);
  });
