const formularioChat = document.getElementById("enviar-mensagem");
const botaoChat = formularioChat.querySelector('button[type="submit"]');
const estadoChat = document.getElementById("estado-envio");
const campoMensagem = formularioChat.elements.mensagem;
const chaveFocoChat = "funnycat.focoChat";
let bloqueioChatAte = 0;
let mensagemLimiteChat = "";
let temporizadorLimiteChat;

function atualizarEsperaChat() {
  clearTimeout(temporizadorLimiteChat);
  const restante = Math.max(0, Math.ceil((bloqueioChatAte - Date.now()) / 1000));
  botaoChat.disabled = campoMensagem.disabled || restante > 0 || campoMensagem.readOnly;
  if (restante > 0) {
    estadoChat.textContent = mensagemLimiteChat + " (" + restante + " s)";
    temporizadorLimiteChat = setTimeout(atualizarEsperaChat, 1000);
  } else if (mensagemLimiteChat) {
    estadoChat.textContent = "";
    mensagemLimiteChat = "";
  }
}

function ajustarAlturaMensagem() {
  campoMensagem.style.height = "auto";
  campoMensagem.style.height = campoMensagem.scrollHeight + "px";
}

formularioChat.classList.add("compositor-adaptavel");
window.addEventListener("resize", ajustarAlturaMensagem);
campoMensagem.addEventListener("input", () => {
  campoMensagem.setCustomValidity(
    campoMensagem.value && !campoMensagem.value.trim() ? formularioChat.dataset.mensagemVazia : ""
  );
  ajustarAlturaMensagem();
});

campoMensagem.addEventListener("keydown", (evento) => {
  if (evento.key !== "Enter" || evento.isComposing || evento.shiftKey ||
      evento.ctrlKey || evento.altKey || evento.metaKey) return;
  evento.preventDefault();
  if (!botaoChat.disabled && campoMensagem.value.trim()) formularioChat.requestSubmit();
});

function mostrarMensagemEnviada(texto) {
  const lista = document.getElementById("mensagens");
  const mensagem = document.createElement("article");
  mensagem.className = "mensagem mensagem-usuario";
  const corpo = document.createElement("div");
  corpo.className = "corpo-mensagem";
  const balao = document.createElement("div");
  balao.className = "balao-mensagem";
  const orelhas = document.createElement("span");
  orelhas.className = "orelhas-balao";
  orelhas.setAttribute("aria-hidden", "true");
  balao.append(orelhas);
  for (const linha of texto.split("\n")) {
    const paragrafo = document.createElement("p");
    paragrafo.textContent = linha;
    balao.append(paragrafo);
  }
  corpo.append(balao);
  mensagem.append(corpo);
  lista.hidden = false;
  const dia = new Intl.DateTimeFormat("sv-SE", {timeZone: "America/Sao_Paulo", dateStyle: "short"}).format(new Date());
  if ([...lista.querySelectorAll("[data-dia]")].at(-1)?.dataset.dia !== dia) {
    const separador = document.createElement("time");
    separador.className = "dia-mensagens";
    separador.dataset.dia = dia;
    separador.dateTime = dia;
    separador.textContent = lista.dataset.hoje;
    lista.append(separador);
  }
  lista.append(mensagem);
  document.querySelector(".chat").classList.add("chat-ativo");
  const saudacao = document.querySelector(".chat > .saudacao");
  if (saudacao) saudacao.hidden = true;
  lista.scrollTop = lista.scrollHeight;
  return mensagem;
}

function atualizarConversa(dados) {
  // O HTML vem do template Django, com texto e fontes escapados no servidor.
  const pagina = new DOMParser().parseFromString(dados.mensagens, "text/html");
  const lista = document.getElementById("mensagens");
  lista.replaceChildren(...pagina.getElementById("mensagens").childNodes);
  const url = new URL(dados.url, location.origin);
  history.replaceState(null, "", url);
  formularioChat.action = url.href;
  document.getElementById("abrir-configuracoes").href = dados.configuracoes_url;
  const navegacao = document.querySelector(".navegacao-chats");
  let chats = navegacao.querySelector(".lista-chats");
  if (!chats) {
    chats = document.createElement("ul");
    chats.className = "lista-chats";
    navegacao.querySelector("#titulo-chats").after(chats);
    document.getElementById("sem-chats")?.remove();
  }
  for (const link of chats.querySelectorAll("a")) link.removeAttribute("aria-current");
  let atual = [...chats.querySelectorAll("a")].find(link => link.href === url.href);
  if (!atual) {
    const linha = document.createElement("li");
    linha.dataset.chat = "";
    atual = document.createElement("a");
    atual.href = url.href;
    atual.rel = "noopener";
    linha.append(atual);
    chats.prepend(linha);
  }
  atual.textContent = dados.titulo;
  atual.setAttribute("aria-current", "page");
  filtrarChats();
  lista.scrollTop = lista.scrollHeight;
  return [...lista.querySelectorAll(".mensagem-bot")].at(-1);
}

formularioChat.addEventListener("submit", async (evento) => {
  if (formularioChat.dataset.atendimento === "novo") {
    if (botaoChat.disabled) { evento.preventDefault(); return; }
    botaoChat.disabled = true;
    formularioChat.setAttribute("aria-busy", "true");
    estadoChat.textContent = formularioChat.dataset.estadoEnvio;
    try { sessionStorage.setItem(chaveFocoChat, "1"); } catch {}
    return;
  }
  evento.preventDefault();
  if (botaoChat.disabled || !formularioChat.reportValidity()) return;
  const texto = campoMensagem.value.trim();
  if (!texto) return;
  const dados = new FormData(formularioChat);
  dados.set("mensagem", texto);
  const atendimento = formularioChat.dataset.atendimento === "aberto";
  const mensagem = atendimento ? null : mostrarMensagemEnviada(texto);
  if (!atendimento) {
    campoMensagem.value = "";
    ajustarAlturaMensagem();
  }
  botaoChat.disabled = true;
  campoMensagem.readOnly = true;
  formularioChat.setAttribute("aria-busy", "true");
  estadoChat.textContent = formularioChat.dataset.estadoEnvio;
  if (!atendimento) window.mascoteChat?.pensar();
  try {
    const resposta = await fetch(formularioChat.action || location.href, {method: "POST", body: dados, headers: {Accept: "application/json"}, credentials: "same-origin"});
    if (!resposta.headers.get("content-type")?.includes("application/json")) throw new Error();
    const retorno = await resposta.json();
    if (resposta.status === 429 && retorno.erro) {
      const separador = mensagem?.previousElementSibling;
      mensagem?.remove();
      if (separador?.hasAttribute("data-dia")) separador.remove();
      const lista = document.getElementById("mensagens");
      if (mensagem && !lista.querySelector(".mensagem")) {
        lista.hidden = true;
        document.querySelector(".chat").classList.remove("chat-ativo");
        const saudacao = document.querySelector(".chat > .saudacao");
        if (saudacao) saudacao.hidden = false;
      }
      if (!atendimento) {
        campoMensagem.value = texto;
        ajustarAlturaMensagem();
      }
      const espera = Math.min(86400, Math.max(1, Number(resposta.headers.get("Retry-After") || retorno.tentar_em) || 60));
      bloqueioChatAte = Date.now() + espera * 1000;
      mensagemLimiteChat = retorno.erro;
      atualizarEsperaChat();
      return;
    }
    if (resposta.status === 400 && retorno.erro) {
      estadoChat.textContent = retorno.erro;
      return;
    }
    if (!resposta.ok) throw new Error();
    if (atendimento) {
      atualizarSuporte(retorno, true);
      campoMensagem.value = "";
      ajustarAlturaMensagem();
    } else {
      const mensagemBot = atualizarConversa(retorno);
      window.mascoteChat?.responder(mensagemBot);
    }
    estadoChat.textContent = "";
  } catch {
    // Não repete o POST: o servidor pode ter salvado a mensagem antes da falha de rede.
    mensagem?.setAttribute("aria-label", formularioChat.dataset.envioIncerto);
    estadoChat.textContent = formularioChat.dataset.erroEnvio;
  } finally {
    if (!atendimento) window.mascoteChat?.pararDePensar();
    campoMensagem.readOnly = false;
    botaoChat.disabled = campoMensagem.disabled || Date.now() < bloqueioChatAte;
    formularioChat.removeAttribute("aria-busy");
    campoMensagem.focus({preventScroll: true});
  }
});

window.addEventListener("pageshow", () => {
  botaoChat.disabled = campoMensagem.disabled || Date.now() < bloqueioChatAte;
  formularioChat.removeAttribute("aria-busy");
  estadoChat.textContent = "";
  ajustarAlturaMensagem();
  if (Date.now() < bloqueioChatAte) atualizarEsperaChat();
  try {
    if (sessionStorage.getItem(chaveFocoChat)) {
      sessionStorage.removeItem(chaveFocoChat);
      campoMensagem.focus({ preventScroll: true });
    }
  } catch {}
});
