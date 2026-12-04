const aplicativo = document.getElementById("aplicativo");
const alternarBarra = document.getElementById("alternar-barra");
const menuConta = document.getElementById("menu-conta");
const telaEstreita = window.matchMedia("(max-width: 800px)");

function ajustarBarra(recolhida) {
  aplicativo.classList.toggle("barra-recolhida", recolhida);
  if (recolhida && menuConta) menuConta.open = false;
  const rotulo = recolhida ? alternarBarra.dataset.expandir : alternarBarra.dataset.recolher;
  alternarBarra.setAttribute("aria-expanded", String(!recolhida));
  alternarBarra.setAttribute("aria-label", rotulo);
  alternarBarra.title = rotulo;
}

ajustarBarra(telaEstreita.matches);
telaEstreita.addEventListener("change", (evento) => ajustarBarra(evento.matches));
alternarBarra.addEventListener("click", () => {
  ajustarBarra(!aplicativo.classList.contains("barra-recolhida"));
});

document.getElementById("area-principal")?.addEventListener("click", () => {
  if (telaEstreita.matches) ajustarBarra(true);
});

if (menuConta) {
  document.addEventListener("click", (evento) => {
    if (!menuConta.contains(evento.target)) menuConta.open = false;
  });
  menuConta.addEventListener("keydown", (evento) => {
    if (evento.key !== "Escape" || !menuConta.open) return;
    menuConta.open = false;
    menuConta.querySelector("summary").focus();
  });
}

const alternarBusca = document.getElementById("alternar-busca");
const buscaChats = document.getElementById("busca-chats");
const termoBusca = document.getElementById("termo-busca");
const semResultados = document.getElementById("sem-resultados");
const semChats = document.getElementById("sem-chats");

function filtrarChats() {
  const idioma = document.documentElement.lang;
  const termo = termoBusca.value.trim().toLocaleLowerCase(idioma);
  let encontrados = 0;
  for (const linha of document.querySelectorAll("[data-chat]")) {
    const corresponde = linha.textContent.toLocaleLowerCase(idioma).includes(termo);
    linha.hidden = !corresponde;
    if (corresponde) encontrados += 1;
  }
  semResultados.hidden = !termo || encontrados > 0;
  if (semChats?.isConnected) semChats.hidden = Boolean(termo);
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

const idioma = document.getElementById("idioma");
idioma?.addEventListener("change", () => idioma.form.requestSubmit());

function abrirEspacoParaOpcoes(evento) {
  const seletor = evento.currentTarget;
  const espaco = parseFloat(getComputedStyle(seletor).scrollMarginBlockEnd);
  if (espaco && innerHeight - seletor.getBoundingClientRect().bottom < espaco) {
    seletor.scrollIntoView({ block: "nearest", inline: "nearest", behavior: "instant" });
  }
}

for (const seletor of document.querySelectorAll(".seletor-campo select")) {
  seletor.addEventListener("focus", abrirEspacoParaOpcoes);
  seletor.addEventListener("pointerdown", abrirEspacoParaOpcoes);
}
