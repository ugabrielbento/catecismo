/* Fides et Veritas — parallax discreto e entrada escalonada.
   Nada aqui mexe no layout: só `translate` e opacidade, sempre sob
   prefers-reduced-motion. */
(function () {
  const semMovimento = matchMedia("(prefers-reduced-motion: reduce)");
  if (semMovimento.matches) {
    document.documentElement.classList.add("fv-sem-movimento");
    return;
  }

  /* --- São Pedro: parallax com o cursor, só em ponteiro fino --- */
  const estatua = document.querySelector(".hero__estatua");
  const temCursor = matchMedia("(hover: hover) and (pointer: fine)").matches;
  if (estatua && temCursor) {
    let pendente = 0;
    let alvoX = 0;
    let alvoY = 0;
    addEventListener(
      "pointermove",
      (e) => {
        alvoX = (e.clientX / innerWidth - 0.5) * -12;
        alvoY = (e.clientY / innerHeight - 0.5) * -8;
        if (!pendente) {
          pendente = requestAnimationFrame(() => {
            // `translate` fica separado de `transform`, para não brigar com
            // a animação de profundidade que já roda no CSS.
            estatua.style.translate = alvoX.toFixed(2) + "px " + alvoY.toFixed(2) + "px";
            pendente = 0;
          });
        }
      },
      { passive: true }
    );
  }

  /* --- Entrada escalonada: cards e chips --- */
  const alvos = document.querySelectorAll(".valor, .chips button");
  if (!alvos.length || !("IntersectionObserver" in window)) return;

  alvos.forEach((el, i) => {
    el.classList.add("fv-reveal");
    el.style.setProperty("--fv-i", String(i % 6));
  });

  const observador = new IntersectionObserver(
    (entradas) => {
      for (const e of entradas) {
        if (!e.isIntersecting) continue;
        e.target.classList.add("fv-in");
        observador.unobserve(e.target);
      }
    },
    { rootMargin: "0px 0px -8% 0px", threshold: 0.15 }
  );

  alvos.forEach((el) => observador.observe(el));

  /* Rede de segurança: se o observador não disparar, nada fica invisível. */
  setTimeout(() => {
    document.querySelectorAll(".fv-reveal:not(.fv-in)").forEach((el) => el.classList.add("fv-in"));
  }, 2500);
})();
