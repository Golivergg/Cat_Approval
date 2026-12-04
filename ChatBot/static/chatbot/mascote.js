(() => {
  const palco = document.getElementById("mascote-chat");
  const canvas = palco?.querySelector("canvas");
  const contexto = canvas?.getContext("2d");
  if (!contexto) return;

  // O atlas do protótipo usa uma célula de 512 × 512 por quadro.
  const tamanho = canvas.width;
  const humano = palco.dataset.personagem === "atendente";
  const neutro = {linha: 0, coluna: humano ? 4 : 0};
  const mesaVazia = {linha: 3, coluna: 5};
  const animacoes = {
    passando: {linha: 1, duracoes: [100, 100, 110, 115, 115, 180]},
    carimbando: {linha: 2, duracoes: [100, 135, 95, 160, 100, 130]},
    saindo: {linha: 3, duracoes: [105, 125, 110, 110, 105, 140]},
    lendo: {linha: 5, duracoes: [420, 155, 215, 300, 145, 195]},
  };
  const atlas = new Image();
  const movimentoReduzido = window.matchMedia("(prefers-reduced-motion: reduce)");
  const chaveTransferencia = "funnycat.transferenciaMascote";
  const fila = [];
  let carregado = false;
  let pensando = false;
  let destino;
  let quadro;
  let ponteiro;
  let piscando = false;
  let folhas = 0;
  let temporizador;
  let temporizadorPiscar;
  let quadroTransicao;
  let quadroOlhar;
  let olharX = 0;
  let olharY = 0;
  let folhaPousou = -Infinity;
  let primeiroCliqueNoRosto = -Infinity;
  let cliquesNoRosto = 0;

  const poseBrava = {linha: 0, coluna: 2, brava: true};

  function desenharCelula({linha, coluna}, x = 0, y = 0, destino = contexto) {
    destino.drawImage(atlas, coluna * tamanho, linha * tamanho, tamanho, tamanho,
      x, y, tamanho, tamanho);
  }

  const telaBrava = document.createElement("canvas");
  telaBrava.width = telaBrava.height = tamanho;
  const camadaBrava = telaBrava.getContext("2d");

  function desenharPose(pose) {
    if (!pose.brava) {
      desenharCelula(pose);
      return;
    }

    camadaBrava.clearRect(0, 0, tamanho, tamanho);
    desenharCelula(pose, 0, 0, camadaBrava);

    camadaBrava.save();
    camadaBrava.beginPath();
    camadaBrava.moveTo(210, 128);
    camadaBrava.lineTo(251, 142);
    camadaBrava.lineTo(251, 164);
    camadaBrava.lineTo(210, 164);
    camadaBrava.closePath();
    camadaBrava.moveTo(267, 142);
    camadaBrava.lineTo(308, 128);
    camadaBrava.lineTo(308, 164);
    camadaBrava.lineTo(267, 164);
    camadaBrava.closePath();
    camadaBrava.clip();
    desenharCelula({linha: 0, coluna: 3}, olharX * .76, 3 + olharY * .65, camadaBrava);
    camadaBrava.restore();

    camadaBrava.save();
    camadaBrava.strokeStyle = "#1c120b";
    camadaBrava.lineCap = "round";
    camadaBrava.lineWidth = 5;
    camadaBrava.beginPath();
    camadaBrava.moveTo(215, 127);
    camadaBrava.quadraticCurveTo(232, 133, 246, 140);
    camadaBrava.moveTo(303, 127);
    camadaBrava.quadraticCurveTo(286, 133, 272, 140);
    camadaBrava.stroke();
    camadaBrava.restore();
    contexto.drawImage(camadaBrava.canvas, 0, 0);
  }

  function desenharOlhos() {
    if (humano && piscando) {
      desenharCelula({linha: 0, coluna: 5});
      contexto.save();
      contexto.strokeStyle = "#1c120b";
      contexto.lineCap = "round";
      contexto.lineWidth = 4;
      contexto.beginPath();
      contexto.moveTo(229, 144);
      contexto.quadraticCurveTo(238, 152, 247, 144);
      contexto.moveTo(277, 144);
      contexto.quadraticCurveTo(286, 152, 295, 144);
      contexto.stroke();
      contexto.restore();
      return;
    }
    if (piscando || Math.hypot(olharX, olharY) < .22) {
      desenharCelula(piscando ? {linha: 0, coluna: 1} : neutro);
      return;
    }
    desenharCelula({linha: 0, coluna: humano ? 5 : 2});
    desenharCelula({linha: 0, coluna: humano ? 6 : 3}, olharX, olharY);
  }

  function alvoDoOlhar() {
    if (!ponteiro) return {x: 0, y: 0};
    const caixa = canvas.getBoundingClientRect();
    const dx = ponteiro.x - (caixa.left + caixa.width * (humano ? 262 : 259) / tamanho);
    const dy = ponteiro.y - (caixa.top + caixa.height * (humano ? 146 : 143) / tamanho);
    const alcance = Math.max(1, Math.hypot(dx, dy) / 110);
    return {
      x: dx / alcance * (humano ? .06 : .075),
      y: dy / alcance * (humano ? .046 : .058),
    };
  }

  function desenharPilha() {
    if (!folhas || humano) return;
    const x = (Math.min(folhas, 8) - 1) * tamanho + 91;
    const y = 4 * tamanho;
    const escala = .28;
    const extras = Math.max(0, folhas - 8);
    const aumento = 106 * extras / (extras + 14);
    const pouso = Math.min(1, Math.max(0, (performance.now() - folhaPousou) / 190));
    const topo = 355 - 344 * escala - aumento - Math.sin(Math.PI * pouso) * 4;
    // A parte de cima mantém a proporção mesmo quando a pilha passa de oito folhas.
    contexto.drawImage(atlas, x, y, 223, 149, 55, topo, 223 * escala, 149 * escala);
    contexto.drawImage(atlas, x, y + 149, 223, 195, 55, topo + 149 * escala,
      223 * escala, 195 * escala + aumento);
  }

  function desenhar() {
    contexto.clearRect(0, 0, tamanho, tamanho);
    if (quadro) desenharPose(quadro);
    else desenharOlhos();
    desenharPilha();
  }

  function atualizarOlhar() {
    if (!carregado || palco.dataset.animacao !== "idle" || quadroOlhar !== undefined) return;
    quadroOlhar = requestAnimationFrame(() => {
      quadroOlhar = undefined;
      if (palco.dataset.animacao !== "idle") return;
      const {x, y} = alvoDoOlhar();
      olharX += (x - olharX) * .26;
      olharY += (y - olharY) * .26;
      desenhar();
      if (Math.hypot(x - olharX, y - olharY) > .08 || performance.now() - folhaPousou < 190) atualizarOlhar();
    });
  }

  function piscar() {
    clearTimeout(temporizadorPiscar);
    if (!carregado || movimentoReduzido.matches || document.hidden ||
        palco.dataset.animacao !== "idle") return;

    temporizadorPiscar = setTimeout(() => {
      piscando = true;
      atualizarOlhar();
      temporizadorPiscar = setTimeout(() => {
        piscando = false;
        atualizarOlhar();
        piscar();
      }, 145);
    }, 2500 + Math.random() * 2600);
  }

  function pararQuadros() {
    clearTimeout(temporizador);
    clearTimeout(temporizadorPiscar);
    cancelAnimationFrame(quadroTransicao);
    piscando = false;
  }

  function repousar() {
    pararQuadros();
    quadro = null;
    delete palco.dataset.reacao;
    if (!carregado || movimentoReduzido.matches) {
      delete palco.dataset.animacao;
      return;
    }
    palco.dataset.animacao = "idle";
    desenhar();
    atualizarOlhar();
    piscar();
  }

  function suavizar(inicio, fim, duracao, terminar) {
    const iniciado = performance.now();
    temporizador = setTimeout(() => {
      cancelAnimationFrame(quadroTransicao);
      terminar();
    }, duracao + 45);

    function animar(agora) {
      const progresso = Math.max(0, Math.min(1, (agora - iniciado) / duracao));
      const mistura = progresso * progresso * (3 - 2 * progresso);
      contexto.clearRect(0, 0, tamanho, tamanho);
      contexto.save();
      contexto.globalAlpha = 1 - mistura;
      desenharPose(inicio);
      contexto.globalAlpha = mistura;
      contexto.globalCompositeOperation = "lighter";
      desenharPose(fim);
      contexto.restore();
      desenharPilha();
      if (progresso < 1) {
        quadroTransicao = requestAnimationFrame(animar);
      } else {
        clearTimeout(temporizador);
        terminar();
      }
    }
    quadroTransicao = requestAnimationFrame(animar);
  }

  function tocar(nome, terminar, inverso = false) {
    pararQuadros();
    const {linha, duracoes} = animacoes[nome];
    const passo = inverso ? -1 : 1;
    let coluna = inverso ? duracoes.length - 1 : 0;
    let primeiro = true;
    palco.dataset.animacao = inverso ? "voltando" : nome;

    function proximo() {
      const anterior = quadro ?? neutro;
      const seguinte = {linha, coluna};
      const duracao = duracoes[coluna];
      const transicao = primeiro ? 85 : 32;
      primeiro = false;
      coluna += passo;
      const avancar = coluna >= 0 && coluna < duracoes.length ? proximo : terminar;
      suavizar(anterior, seguinte, transicao, () => {
        quadro = seguinte;
        desenhar();
        temporizador = setTimeout(avancar, duracao - transicao);
      });
    }
    proximo();
  }

  function dissolver(inicio, fim, terminar) {
    pararQuadros();
    palco.dataset.animacao = "transicao";
    suavizar(inicio, fim, 180, terminar);
  }

  const seletorFolhas = '#mensagens .mensagem-bot:is([data-status-resposta="respondido"], [data-status-resposta="conversa"])';

  function contarFolhas() {
    return document.querySelectorAll(seletorFolhas).length;
  }

  function atualizarFolhas(total) {
    folhas = total;
    palco.dataset.folhas = String(total);
  }

  function reacaoDaResposta(mensagem) {
    const status = mensagem.dataset.statusResposta;
    if (status === "abstencao" || status === "conflito") return "confusao";
    if (status !== "respondido" && status !== "conversa") return null;

    const conclusao = mensagem.querySelector(".balao-mensagem > p")?.textContent.trim() ?? "";
    if (/^(?:sim|yes)(?=$|[\s,.:;!?])/iu.test(conclusao)) return "aprovacao";
    if (/^(?:(?:não|no)(?=\s*[,.:;!?]|$)|não (?:pode|é permitido|é possível)\b)/iu.test(conclusao)) {
      return "reprovacao";
    }
    return "carimbo";
  }

  function mostrarPoseBrava(estado) {
    pararQuadros();
    palco.dataset.animacao = estado;
    if (estado === "confusao") palco.dataset.reacao = estado;

    suavizar(quadro ?? neutro, poseBrava, 170, () => {
      quadro = poseBrava;
      desenhar();
      temporizador = setTimeout(() => {
        delete palco.dataset.reacao;
        suavizar(quadro, neutro, 170, () => {
          quadro = neutro;
          continuar();
        });
      }, 720);
    });
  }

  function continuar() {
    if (!carregado || destino || movimentoReduzido.matches) return;
    const reacao = fila.shift();
    if (!reacao) {
      if (pensando) tocar("lendo", continuar);
      else repousar();
      return;
    }

    if (reacao === "confusao") {
      mostrarPoseBrava(reacao);
      return;
    }

    if (reacao !== "carimbo") palco.dataset.reacao = reacao;
    tocar("carimbando", () => {
      delete palco.dataset.reacao;
      tocar("passando", () => {
        atualizarFolhas(folhas + 1);
        folhaPousou = performance.now();
        suavizar(quadro, neutro, 165, () => {
          quadro = neutro;
          continuar();
        });
      });
    });
  }

  function atualizarAnimacao() {
    if (!palco.dataset.animacao || palco.dataset.animacao === "idle" ||
        palco.dataset.animacao === "lendo") continuar();
  }

  if (!humano) {
    canvas.addEventListener("click", (evento) => {
      if (palco.dataset.animacao !== "idle" || evento.button !== 0) return;

      const caixa = canvas.getBoundingClientRect();
      const x = (evento.clientX - caixa.left) * tamanho / caixa.width;
      const y = (evento.clientY - caixa.top) * tamanho / caixa.height;
      // O rosto ocupa esta elipse no quadro de repouso de 512 × 512.
      if (Math.hypot((x - 256) / 91, (y - 133) / 71) > 1) {
        cliquesNoRosto = 0;
        return;
      }

      const agora = performance.now();
      if (cliquesNoRosto === 0 || agora - primeiroCliqueNoRosto > 1000) {
        cliquesNoRosto = 0;
        primeiroCliqueNoRosto = agora;
      }
      cliquesNoRosto += 1;
      if (cliquesNoRosto === 3) {
        cliquesNoRosto = 0;
        mostrarPoseBrava("raiva");
      }
    });

    window.mascoteChat = {
      pensar() {
        pensando = true;
        atualizarAnimacao();
      },
      responder(mensagem) {
        pensando = false;
        if (mensagem && mensagem.dataset.statusResposta !== "erro" && !destino) {
          if (movimentoReduzido.matches) atualizarFolhas(contarFolhas());
          else {
            const reacao = reacaoDaResposta(mensagem);
            if (reacao) fila.push(reacao);
          }
        }
        atualizarAnimacao();
      },
      pararDePensar() {
        if (!pensando) return;
        pensando = false;
        atualizarAnimacao();
      },
    };
  }

  function navegar() {
    pararQuadros();
    document.dispatchEvent(new Event("navegacao-chat"));
    window.location.assign(destino);
  }

  document.addEventListener("click", (evento) => {
    const link = evento.target.closest("a[data-transferencia-suporte]");
    if (!link || evento.defaultPrevented || evento.button !== 0 || evento.ctrlKey ||
        evento.metaKey || evento.shiftKey || evento.altKey || link.origin !== location.origin ||
        !carregado || movimentoReduzido.matches) return;

    evento.preventDefault();
    if (destino) return;
    destino = link.href;
    delete palco.dataset.reacao;
    link.closest("dialog[open]")?.close();
    palco.scrollIntoView({block: "nearest"});
    try {
      sessionStorage.setItem(chaveTransferencia, JSON.stringify({destino, criada: Date.now()}));
    } catch {}

    if (humano) dissolver(neutro, mesaVazia, navegar);
    else tocar("saindo", navegar);
  });

  function recebeuTransferencia() {
    try {
      const dados = JSON.parse(sessionStorage.getItem(chaveTransferencia));
      sessionStorage.removeItem(chaveTransferencia);
      return dados?.destino === location.href && Date.now() - dados.criada < 10_000;
    } catch {
      return false;
    }
  }

  window.addEventListener("pointermove", (evento) => {
    if (evento.pointerType === "touch") return;
    ponteiro = {x: evento.clientX, y: evento.clientY};
    atualizarOlhar();
  });

  function centralizarOlhos() {
    ponteiro = undefined;
    atualizarOlhar();
  }

  window.addEventListener("pointerout", (evento) => {
    if (evento.relatedTarget === null) centralizarOlhos();
  });
  window.addEventListener("blur", centralizarOlhos);
  window.addEventListener("resize", atualizarOlhar);
  window.addEventListener("scroll", atualizarOlhar, {capture: true, passive: true});
  document.addEventListener("visibilitychange", piscar);

  movimentoReduzido.addEventListener("change", () => {
    if (destino) {
      navegar();
      return;
    }
    fila.length = 0;
    atualizarFolhas(contarFolhas());
    repousar();
    continuar();
  });

  window.addEventListener("pageshow", (evento) => {
    if (!evento.persisted) return;
    destino = undefined;
    pensando = false;
    fila.length = 0;
    atualizarFolhas(contarFolhas());
    repousar();
  });

  atualizarFolhas(contarFolhas());
  atlas.addEventListener("load", () => {
    carregado = true;
    const chegou = recebeuTransferencia();
    if (chegou && !movimentoReduzido.matches) {
      if (humano) dissolver(mesaVazia, neutro, continuar);
      else {
        quadro = mesaVazia;
        tocar("saindo", continuar, true);
      }
    } else {
      continuar();
    }
  });
  atlas.src = palco.dataset.sprites;
})();
