/* Timeline histórica — componente reutilizável.
   Recebe uma lista de itens (mesmo shape de data/papas.json) e monta uma faixa
   horizontal de retratos ligados por uma linha, com painel de detalhe.

   Uso:
     Timeline.mount(elemento, itens, { detalhe: document.getElementById("id") })
   Qualquer elemento com [data-timeline] e [data-src] se auto-inicializa.
*/
(function () {
  "use strict";

  const motionOK = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ALGARISMOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
    "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI"];

  const romano = (n) => ALGARISMOS[Number(n) - 1] || String(n);
  const limpo = (v) => (v && v !== "—" ? v : "—");

  // "assets/papas/leo-xiv.png" -> "assets/papas/thumbs/leo-xiv.webp"
  // Sem a miniatura o navegador ainda acha o original.
  const miniatura = (caminho) =>
    caminho ? caminho.replace(/^(.*\/)([^/]+)\.\w+$/i, "$1thumbs/$2.webp") : "";

  function periodo(item) {
    const inicio = item.inicio && item.inicio !== "—" ? item.inicio : "";
    const fim = item.fim && item.fim !== "—" ? item.fim : "";
    if (!inicio && !fim) return "Datas não registradas na lista da Santa Sé";
    if (!inicio) return "até " + fim;
    if (!fim) return "desde " + inicio;
    return inicio + " a " + fim;
  }

  function retrato(item, classe) {
    const quadro = document.createElement("span");
    quadro.className = classe;
    if (!item.img) {
      quadro.classList.add(classe + "--vazio");
      quadro.textContent = (item.nome || "?").charAt(0);
      return quadro;
    }
    const img = document.createElement("img");
    img.src = miniatura(item.img);
    img.alt = "Retrato de " + item.nome;
    img.width = 84;
    img.height = 84;
    img.loading = "lazy";
    img.decoding = "async";
    // Fallback: se a miniatura não existir, tenta o retrato grande.
    img.addEventListener("error", () => {
      if (img.dataset.original) {
        quadro.classList.add(classe + "--vazio");
        quadro.textContent = (item.nome || "?").charAt(0);
        img.remove();
        return;
      }
      img.dataset.original = "1";
      img.src = item.img;
    });
    quadro.append(img);
    return quadro;
  }

  function mount(raiz, itens, opcoes) {
    const opts = opcoes || {};
    const trilha = raiz.querySelector(".timeline__trilha");
    const painel = opts.detalhe || document.querySelector("[data-timeline-detalhe]");
    if (!trilha || !Array.isArray(itens) || !itens.length) return null;

    const botoes = [];
    let atual = -1;

    // Agrupa por século: um bloco por era, com a linha própria.
    for (const item of itens) {
      const era = item.seculo || "";
      const ultimo = trilha.lastElementChild;
      if (!ultimo || ultimo.dataset.era !== era) {
        const grupo = document.createElement("li");
        grupo.className = "timeline__grupo";
        grupo.dataset.era = era;
        grupo.innerHTML =
          '<p class="timeline__era">Século ' + romano(era) + "</p>" +
          '<ol class="timeline__era-lista"></ol>';
        trilha.append(grupo);
      }
      const lista = trilha.lastElementChild.querySelector(".timeline__era-lista");

      const li = document.createElement("li");
      li.className = "timeline__item";
      const botao = document.createElement("button");
      botao.type = "button";
      botao.className = "timeline__papa";
      botao.dataset.n = String(item.n);
      botao.append(retrato(item, "timeline__retrato"));
      const nome = document.createElement("span");
      nome.className = "timeline__nome";
      nome.textContent = item.nome;
      botao.append(nome);
      li.append(botao);
      lista.append(li);
      botoes.push(botao);
    }

    // Roving tabindex: a trilha é um alvo só na ordem do Tab.
    botoes.forEach((b, i) => b.setAttribute("tabindex", i === 0 ? "0" : "-1"));

    function selecionar(indice, focar) {
      if (indice < 0 || indice >= botoes.length) return;
      const anterior = botoes[atual];
      if (anterior) {
        anterior.classList.remove("is-ativo");
        anterior.removeAttribute("aria-current");
        anterior.setAttribute("tabindex", "-1");
      }
      atual = indice;
      const botao = botoes[atual];
      botao.classList.add("is-ativo");
      botao.setAttribute("aria-current", "true");
      botao.setAttribute("tabindex", "0");
      if (focar) botao.focus({ preventScroll: true });
      botao.scrollIntoView({
        inline: "center",
        block: "nearest",
        behavior: motionOK ? "smooth" : "auto",
      });
      if (painel) preencher(itemDe(botao));
    }

    const itemDe = (botao) => itens.find((i) => String(i.n) === botao.dataset.n);

    function preencher(item) {
      if (!item) return;
      painel.querySelector("[data-campo='seculo']").textContent =
        item.seculo ? "Sumo Pontífice · Século " + romano(item.seculo) : "Sumo Pontífice";
      painel.querySelector("[data-campo='nome']").textContent = item.nome;
      painel.querySelector("[data-campo='periodo']").textContent = "Pontificado " + periodo(item) + ".";
      painel.querySelector("[data-campo='nascimento']").textContent = limpo(item.nascimento);
      painel.querySelector("[data-campo='local']").textContent = limpo(item.local);
      painel.querySelector("[data-campo='seculo-valor']").textContent =
        item.seculo ? romano(item.seculo) : "—";

      const foto = painel.querySelector("[data-campo='retrato']");
      foto.textContent = "";
      foto.classList.toggle("is-vazio", !item.img);
      if (item.img) {
        const img = document.createElement("img");
        img.src = miniatura(item.img);
        img.alt = "Retrato de " + item.nome;
        img.width = 120;
        img.height = 120;
        foto.append(img);
      } else {
        foto.textContent = item.nome.charAt(0);
      }

      const vaticano = painel.querySelector("[data-campo='vaticano']");
      if (item.url) {
        vaticano.href = item.url;
        vaticano.hidden = false;
      } else {
        vaticano.hidden = true;
      }
      painel.querySelector("[data-campo='catecismo']").href =
        "./?q=" + encodeURIComponent(item.nome || "");
      painel.hidden = false;
    }

    trilha.addEventListener("click", (e) => {
      const botao = e.target.closest(".timeline__papa");
      if (!botao) return;
      selecionar(botoes.indexOf(botao), false);
    });

    trilha.addEventListener("keydown", (e) => {
      const passo = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (!passo) return;
      e.preventDefault();
      selecionar((atual < 0 ? 0 : atual + passo), true);
    });

    // Setas: uma "página" da faixa, sem perder o item atual de vista.
    for (const seta of raiz.querySelectorAll("[data-seta]")) {
      seta.addEventListener("click", () => {
        const direcao = seta.dataset.seta === "proximo" ? 1 : -1;
        trilha.scrollBy({
          left: direcao * trilha.clientWidth * 0.8,
          behavior: motionOK ? "smooth" : "auto",
        });
      });
    }

    if (painel) {
      painel.querySelector("[data-fechar]")?.addEventListener("click", () => {
        painel.hidden = true;
        botoes[atual]?.classList.remove("is-ativo");
        botoes[atual]?.removeAttribute("aria-current");
        atual = -1;
      });
    }

    return { selecionar: (n) => selecionar(botoes.findIndex((b) => Number(b.dataset.n) === n), true) };
  }

  window.Timeline = { mount: mount };

  for (const raiz of document.querySelectorAll("[data-timeline]")) {
    const src = raiz.dataset.src;
    if (!src) continue;
    fetch(src)
      .then((r) => {
        if (!r.ok) throw new Error(src + ": HTTP " + r.status);
        return r.json();
      })
      .then((dados) => {
        // data-ordem="desc" mostra do papa atual para o primeiro. Os dados
        // continuam crescentes em disco (1..267), que é o que papas.py valida.
        const itens = raiz.dataset.ordem === "desc" ? dados.slice().reverse() : dados;
        mount(raiz, itens);
      })
      .catch((erro) => {
        const aviso = raiz.querySelector("[data-timeline-erro]");
        if (aviso) aviso.hidden = false;
        console.error(erro);
      });
  }
})();
