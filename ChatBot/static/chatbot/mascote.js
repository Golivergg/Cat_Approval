(() => {
  const palco = document.getElementById("mascote-chat");
  const canvas = palco.querySelector("canvas");
  const contexto = canvas.getContext("2d");
  if (!contexto) return;

  // Cada linha da folha de sprites contém seis quadros de 512 × 512.
  const animacoes = {
    lendo: {linha: 0, duracoes: [420, 155, 215, 300, 145, 195]},
    carimbando: {linha: 1, duracoes: [100, 135, 95, 160, 100, 130]},
    passando: {linha: 2, duracoes: [100, 100, 110, 115, 115, 180]},
    saindo: {linha: 3, duracoes: [105, 125, 110, 110, 105, 140]},
  };
  const atlas = new Image();
  const movimentoReduzido = window.matchMedia("(prefers-reduced-motion: reduce)");
  let carregado = false;
  let pensando = false;
  let respostasPendentes = 0;
  let transferindo = false;
  let temporizador;

  function repousar() {
    clearTimeout(temporizador);
    delete palco.dataset.animacao;
  }

  function tocar(nome, aoTerminar) {
    clearTimeout(temporizador);
    const {linha, duracoes} = animacoes[nome];
    const tamanho = canvas.width;
    let quadro = 0;
    palco.dataset.animacao = nome;

    function desenhar() {
      contexto.clearRect(0, 0, tamanho, tamanho);
      contexto.drawImage(atlas, quadro * tamanho, linha * tamanho, tamanho, tamanho,
        0, 0, tamanho, tamanho);
      const duracao = duracoes[quadro++];
      temporizador = setTimeout(quadro < duracoes.length ? desenhar : aoTerminar, duracao);
    }

    desenhar();
  }

  function proximaAnimacao() {
    if (!carregado || transferindo || movimentoReduzido.matches) return;
    if (respostasPendentes) {
      respostasPendentes--;
      tocar("carimbando", () => tocar("passando", proximaAnimacao));
    } else if (pensando) {
      tocar("lendo", proximaAnimacao);
    } else {
      repousar();
    }
  }

  function atualizarAnimacao() {
    const atual = palco.dataset.animacao;
    if (atual !== "carimbando" && atual !== "passando") proximaAnimacao();
  }

  window.mascoteChat = {
    pensar() {
      pensando = true;
      atualizarAnimacao();
    },
    responder() {
      pensando = false;
      if (movimentoReduzido.matches || transferindo) return;
      respostasPendentes++;
      atualizarAnimacao();
    },
    pararDePensar() {
      if (!pensando) return;
      pensando = false;
      atualizarAnimacao();
    },
  };

  atlas.addEventListener("load", () => {
    carregado = true;
    proximaAnimacao();
  });
  atlas.src = palco.dataset.sprites;

  movimentoReduzido.addEventListener("change", () => {
    if (transferindo) return;
    if (movimentoReduzido.matches) {
      respostasPendentes = 0;
      repousar();
    } else {
      proximaAnimacao();
    }
  });

  document.addEventListener("click", (evento) => {
    const link = evento.target.closest("a[data-transferencia-suporte]");
    if (!link || evento.defaultPrevented || evento.button !== 0 || evento.ctrlKey ||
        evento.metaKey || evento.shiftKey || evento.altKey || !carregado || movimentoReduzido.matches) return;

    evento.preventDefault();
    if (transferindo) return;
    transferindo = true;
    const destino = link.href;
    link.closest("dialog[open]")?.close();
    palco.scrollIntoView({block: "nearest"});
    tocar("saindo", () => {
      document.dispatchEvent(new Event("navegacao-chat"));
      window.location.assign(destino);
    });
  });

  window.addEventListener("pageshow", (evento) => {
    if (!evento.persisted) return;
    pensando = false;
    respostasPendentes = 0;
    transferindo = false;
    repousar();
  });
})();
