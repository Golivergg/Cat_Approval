(() => {
  const sistema = window.matchMedia("(prefers-color-scheme: dark)");
  const movimentoReduzido = window.matchMedia("(prefers-reduced-motion: reduce)");
  const chave = "funnycat.tema";
  let preferencia;

  function carregarPreferencia() {
    try {
      const valor = localStorage.getItem(chave);
      return valor === "claro" || valor === "escuro" ? valor : undefined;
    } catch {
      return undefined;
    }
  }

  function aplicarTema() {
    const tema = preferencia ?? (sistema.matches ? "escuro" : "claro");
    document.documentElement.dataset.tema = tema;
    const controle = document.querySelector(`.opcoes-tema input[value="${tema}"]`);
    if (controle) controle.checked = true;
  }

  preferencia = carregarPreferencia();
  aplicarTema();
  sistema.addEventListener("change", aplicarTema);
  window.addEventListener("storage", (evento) => {
    if (evento.key !== chave && evento.key !== null) return;
    preferencia = carregarPreferencia();
    aplicarTema();
  });

  document.addEventListener("DOMContentLoaded", () => {
    aplicarTema();
    document.querySelector(".opcoes-tema")?.addEventListener("change", (evento) => {
      preferencia = evento.target.value;
      try {
        localStorage.setItem(chave, preferencia);
      } catch {
        // O tema ainda pode ser aplicado nesta página.
      }
      if (document.startViewTransition && !movimentoReduzido.matches) {
        document.startViewTransition(aplicarTema);
      } else {
        aplicarTema();
      }
    });
  });
})();
