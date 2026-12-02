const scriptVisitante = document.currentScript;
const chaveAba = "chatbot.aba";
const aba = sessionStorage.getItem(chaveAba) || Array.from(
  crypto.getRandomValues(new Uint8Array(16)), (byte) => byte.toString(16).padStart(2, "0")
).join("").replace(/^(........)(....)(....)(....)/, "$1-$2-$3-$4-");
sessionStorage.setItem(chaveAba, aba);

const inicio = new URL(scriptVisitante.dataset.inicio, location.href);
inicio.searchParams.set("aba", aba);

if (scriptVisitante.dataset.aba !== aba) {
  location.replace(inicio.href);
} else {
  const csrf = document.querySelector("#enviar-mensagem [name=csrfmiddlewaretoken]").value;
  const endereco = scriptVisitante.dataset.atualizar;
  const dados = new URLSearchParams({
    aba,
    pagina: scriptVisitante.dataset.pagina,
    csrfmiddlewaretoken: csrf,
  });
  let navegandoNoChat = false;

  function renovarAba() {
    fetch(endereco, { method: "POST", body: dados }).then((resposta) => {
      if (resposta.status === 410 && document.visibilityState === "visible") {
        location.replace(inicio.href);
      }
    }).catch(() => {});
  }

  setInterval(renovarAba, 30000);
  document.querySelector("#enviar-mensagem").addEventListener("submit", () => {
    navegandoNoChat = true;
  });
  document.querySelector("nav").addEventListener("click", (evento) => {
    if (evento.target.closest("a") && !evento.defaultPrevented &&
        evento.button === 0 && !evento.ctrlKey && !evento.metaKey &&
        !evento.shiftKey && !evento.altKey) {
      navegandoNoChat = true;
    }
  });
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") {
      renovarAba();
    }
  });
  window.addEventListener("pageshow", (evento) => {
    if (evento.persisted) {
      location.reload();
    }
  });
  window.addEventListener("pagehide", () => {
    if (navegandoNoChat) {
      return;
    }
    const encerramento = new URLSearchParams(dados);
    encerramento.set("fechando", "1");
    navigator.sendBeacon(endereco, encerramento);
  });
}
