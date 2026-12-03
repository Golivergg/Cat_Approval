const aplicativo = document.getElementById("aplicativo");
const alternarBarra = document.getElementById("alternar-barra");
const telaEstreita = window.matchMedia("(max-width: 800px)");

function ajustarBarra(recolhida) {
  aplicativo.classList.toggle("barra-recolhida", recolhida);
  const rotulo = recolhida ? "Expandir barra lateral" : "Recolher barra lateral";
  alternarBarra.setAttribute("aria-expanded", String(!recolhida));
  alternarBarra.setAttribute("aria-label", rotulo);
  alternarBarra.title = rotulo;
}

ajustarBarra(telaEstreita.matches);
telaEstreita.addEventListener("change", (evento) => ajustarBarra(evento.matches));
alternarBarra.addEventListener("click", () => {
  ajustarBarra(!aplicativo.classList.contains("barra-recolhida"));
});

const alternarBusca = document.getElementById("alternar-busca");
const buscaChats = document.getElementById("busca-chats");
const termoBusca = document.getElementById("termo-busca");
const linhasChat = document.querySelectorAll("[data-chat]");
const semResultados = document.getElementById("sem-resultados");
const semChats = document.getElementById("sem-chats");

function filtrarChats() {
  const termo = termoBusca.value.trim().toLocaleLowerCase("pt-BR");
  let encontrados = 0;
  for (const linha of linhasChat) {
    const corresponde = linha.textContent.toLocaleLowerCase("pt-BR").includes(termo);
    linha.hidden = !corresponde;
    if (corresponde) encontrados += 1;
  }
  semResultados.hidden = !termo || encontrados > 0;
  if (semChats) semChats.hidden = Boolean(termo);
}

function mostrarBusca(aberta) {
  buscaChats.hidden = !aberta;
  alternarBusca.setAttribute("aria-expanded", String(aberta));
  if (aberta) {
    termoBusca.focus();
  } else {
    termoBusca.value = "";
    filtrarChats();
    alternarBusca.focus();
  }
}

alternarBusca?.addEventListener("click", () => mostrarBusca(buscaChats.hidden));
termoBusca?.addEventListener("input", filtrarChats);
termoBusca?.addEventListener("keydown", (evento) => {
  if (evento.key === "Escape") mostrarBusca(false);
});

const ajuda = document.getElementById("painel-ajuda");
document.getElementById("abrir-ajuda")?.addEventListener("click", () => ajuda.showModal());

const mensagens = document.getElementById("mensagens");
if (mensagens) mensagens.scrollTop = mensagens.scrollHeight;
