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
    campoMensagem.value && !campoMensagem.value.trim() ? "Digite uma mensagem antes de enviar." : ""
  );
  ajustarAlturaMensagem();
});

campoMensagem.addEventListener("keydown", (evento) => {
  if (evento.key !== "Enter" || evento.isComposing || evento.shiftKey ||
      evento.ctrlKey || evento.altKey || evento.metaKey) return;
  evento.preventDefault();
  if (!botaoChat.disabled && campoMensagem.value.trim()) formularioChat.requestSubmit();
});

formularioChat.addEventListener("submit", (evento) => {
  if (botaoChat.disabled) { evento.preventDefault(); return; }
  botaoChat.disabled = true;
  formularioChat.setAttribute("aria-busy", "true");
  estadoChat.textContent = formularioChat.dataset.estadoEnvio || "Consultando os documentos...";
  try { sessionStorage.setItem(chaveFocoChat, "1"); } catch {}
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
