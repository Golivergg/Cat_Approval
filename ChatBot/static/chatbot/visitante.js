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
  const formularios = document.querySelectorAll("#enviar-mensagem, #formulario-conta, #formulario-idioma");
  const csrf = scriptVisitante.dataset.csrf;
  const endereco = scriptVisitante.dataset.atualizar;
  const dados = new URLSearchParams({
    aba,
    pagina: scriptVisitante.dataset.pagina,
    csrfmiddlewaretoken: csrf,
  });
  let navegandoNoChat = false;
  let proximaRenovacao = 0;

  function renovarAba() {
    if (Date.now() < proximaRenovacao) return;
    fetch(endereco, { method: "POST", body: dados }).then((resposta) => {
      if (resposta.status === 429 || resposta.status === 503) {
        proximaRenovacao = Date.now() + Math.min(86400, Math.max(1, Number(resposta.headers.get("Retry-After")) || 60)) * 1000;
        return;
      }
      if (resposta.status === 410 && document.visibilityState === "visible") {
        location.replace(inicio.href);
      }
    }).catch(() => {});
  }

  setInterval(renovarAba, 30000);
  for (const formulario of formularios) {
    formulario.addEventListener("submit", (evento) => {
      if (!evento.defaultPrevented) navegandoNoChat = true;
    });
  }
  document.addEventListener("click", (evento) => {
    const link = evento.target.closest("nav a, a[data-navegacao-chat]");
    const modificador = evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey;
    if (link && !evento.defaultPrevented && evento.button === 0 && !modificador) {
      navegandoNoChat = true;
    }
  });
  document.addEventListener("navegacao-chat", () => {
    navegandoNoChat = true;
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
