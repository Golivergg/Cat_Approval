const listaAtendimentos = document.getElementById("lista-atendimentos");
const historicoSuporte = document.getElementById("mensagens");
let htmlAtendimentos = listaAtendimentos.innerHTML;
let versaoSuporte = 0;
let proximaConsultaSuporte = 0;

function atualizarSuporte(dados, enviado = false) {
  if (enviado) versaoSuporte += 1;
  const parser = new DOMParser();
  if (dados.atendimentos !== htmlAtendimentos && !listaAtendimentos.contains(document.activeElement)) {
    listaAtendimentos.replaceChildren(...parser.parseFromString(dados.atendimentos, "text/html").body.childNodes);
    htmlAtendimentos = dados.atendimentos;
  }
  if (!historicoSuporte) return;

  const novos = [...parser.parseFromString(dados.mensagens, "text/html").body.children];
  const atuais = [...historicoSuporte.children];
  const mesmoInicio = atuais.every((el, i) => novos[i] &&
    el.dataset.mensagem === novos[i].dataset.mensagem && el.dataset.dia === novos[i].dataset.dia);
  if (mesmoInicio) {
    for (const [i, el] of atuais.entries()) {
      if (el.dataset.dia && el.textContent !== novos[i].textContent) el.textContent = novos[i].textContent;
    }
    if (atuais.length === novos.length) return;
  }
  const noFim = historicoSuporte.scrollHeight - historicoSuporte.scrollTop - historicoSuporte.clientHeight < 32;
  const posicao = historicoSuporte.scrollTop;
  if (mesmoInicio) {
    historicoSuporte.append(...novos.slice(atuais.length));
  } else {
    historicoSuporte.replaceChildren(...novos);
  }
  historicoSuporte.scrollTop = enviado || noFim ? historicoSuporte.scrollHeight : posicao;
}

async function consultarSuporte() {
  if (document.visibilityState !== "visible" || Date.now() < proximaConsultaSuporte) return;
  const versao = versaoSuporte;
  const resposta = await fetch(location.href, {
    headers: { Accept: "application/json" },
    signal: AbortSignal.timeout(8000),
  });
  if (resposta.status === 429 || resposta.status === 503) {
    proximaConsultaSuporte = Date.now() + Math.min(86400, Math.max(1, Number(resposta.headers.get("Retry-After")) || 60)) * 1000;
    return;
  }
  if (resposta.status === 404 || resposta.status === 410) {
    location.replace(document.getElementById("aplicativo").dataset.inicioSuporte);
    return;
  }
  if (!resposta.ok) return;
  const dados = await resposta.json();
  if (versao === versaoSuporte) atualizarSuporte(dados);
}

async function manterSuporteAtualizado() {
  try {
    await consultarSuporte();
  } catch {
    // A consulta seguinte tenta recuperar a conexão, sem repetir envios.
  } finally {
    window.setTimeout(manterSuporteAtualizado, Math.max(1500, proximaConsultaSuporte - Date.now()));
  }
}

manterSuporteAtualizado();
