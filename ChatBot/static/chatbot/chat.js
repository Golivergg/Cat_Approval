const formularioChat = document.getElementById("enviar-mensagem");
const botaoChat = formularioChat.querySelector('button[type="submit"]');
const estadoChat = document.getElementById("estado-envio");
const campoMensagem = formularioChat.elements.mensagem;
const chaveFocoChat = "funnycat.focoChat";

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
  const horario = document.createElement("time");
  horario.className = "horario";
  const agora = new Date();
  horario.dateTime = agora.toISOString();
  horario.textContent = new Intl.DateTimeFormat(document.documentElement.lang, {timeZone: "America/Sao_Paulo", dateStyle: "short", timeStyle: "short"}).format(agora);
  corpo.append(balao, horario);
  mensagem.append(corpo);
  lista.hidden = false;
  lista.append(mensagem);
  document.querySelector(".chat").classList.add("chat-ativo");
  document.querySelector(".chat > .saudacao")?.remove();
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
    atual.textContent = dados.titulo;
    linha.append(atual);
    chats.prepend(linha);
  }
  atual.setAttribute("aria-current", "page");
  filtrarChats();
  lista.scrollTop = lista.scrollHeight;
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
  try {
    const resposta = await fetch(formularioChat.action || location.href, {method: "POST", body: dados, headers: {Accept: "application/json"}, credentials: "same-origin"});
    if (!resposta.headers.get("content-type")?.includes("application/json")) throw new Error();
    const retorno = await resposta.json();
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
      atualizarConversa(retorno);
    }
    estadoChat.textContent = "";
  } catch {
    // Não repete o POST: o servidor pode ter salvado a mensagem antes da falha de rede.
    mensagem?.setAttribute("aria-label", formularioChat.dataset.envioIncerto);
    estadoChat.textContent = formularioChat.dataset.erroEnvio;
  } finally {
    botaoChat.disabled = campoMensagem.disabled;
    campoMensagem.readOnly = false;
    formularioChat.removeAttribute("aria-busy");
    campoMensagem.focus({preventScroll: true});
  }
});

window.addEventListener("pageshow", () => {
  botaoChat.disabled = campoMensagem.disabled;
  formularioChat.removeAttribute("aria-busy");
  estadoChat.textContent = "";
  ajustarAlturaMensagem();
  try {
    if (sessionStorage.getItem(chaveFocoChat)) {
      sessionStorage.removeItem(chaveFocoChat);
      campoMensagem.focus({ preventScroll: true });
    }
  } catch {}
});
