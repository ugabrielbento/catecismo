/* Menu do cabeçalho no mobile: o mesmo <nav> do desktop vira painel suspenso.
   Sem duplicar links — o botão só controla a classe .is-aberto no <header>. */
(function () {
  const topo = document.querySelector(".topo");
  const botao = document.getElementById("abrir-menu");
  const menu = document.getElementById("menu-principal");
  if (!topo || !botao || !menu) return;

  function abrir(estado) {
    topo.classList.toggle("is-aberto", estado);
    botao.setAttribute("aria-expanded", String(estado));
    botao.setAttribute("aria-label", estado ? "Fechar menu" : "Abrir menu");
  }

  botao.addEventListener("click", () => abrir(!topo.classList.contains("is-aberto")));

  // Tocar num link já navega; fecha para não reabrir aberto ao voltar.
  menu.addEventListener("click", (e) => {
    if (e.target.closest("a")) abrir(false);
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && topo.classList.contains("is-aberto")) {
      abrir(false);
      botao.focus();
    }
  });

  document.addEventListener("click", (e) => {
    if (topo.classList.contains("is-aberto") && !topo.contains(e.target)) abrir(false);
  });
})();
