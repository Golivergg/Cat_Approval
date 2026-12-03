const formularioChat = document.getElementById("enviar-mensagem");
const botaoChat = formularioChat.querySelector('button[type="submit"]');
const estadoChat = document.getElementById("estado-envio");

formularioChat.addEventListener("submit", (evento) => {
  if (botaoChat.disabled) { evento.preventDefault(); return; }
  botaoChat.disabled = true;
  formularioChat.setAttribute("aria-busy", "true");
  estadoChat.textContent = "Consultando os documentos...";
});

window.addEventListener("pageshow", () => {
  botaoChat.disabled = formularioChat.elements.mensagem.disabled;
  formularioChat.removeAttribute("aria-busy");
  estadoChat.textContent = "";
});
