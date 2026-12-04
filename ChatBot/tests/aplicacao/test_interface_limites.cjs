
/* Teste de comportamento com DOM e relógio simulados; não usa API nem substitui teste visual. */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const path = require("node:path");
class Element {
  constructor() { this.children = []; this.attributes = {}; this.dataset = {}; this.classList = {add() {}, remove() {}}; this.style = {}; this.value = ""; this.disabled = false; this.readOnly = false; this.hidden = true; this.scrollHeight = 50; }
  append(...items) { for (const item of items) { item.parent = this; this.children.push(item); } }
  remove() { if (this.parent) this.parent.children = this.parent.children.filter(item => item !== this); }
  setAttribute(key, value) { this.attributes[key] = value; }
  removeAttribute(key) { delete this.attributes[key]; }
  addEventListener(type, callback) { this[type] = callback; }
  querySelector(selector) { return selector === ".mensagem" ? this.children.find(item => item.className?.includes("mensagem-")) || null : null; }
  querySelectorAll(selector) { return selector === "[data-dia]" ? this.children.filter(item => item.dataset.dia) : []; }
  hasAttribute(key) { return key === "data-dia" && Boolean(this.dataset.dia); }
  get previousElementSibling() { return this.parent?.children[this.parent.children.indexOf(this) - 1]; }
  focus() {}
}
const form = new Element(), button = new Element(), field = new Element(), state = new Element(), list = new Element(), hello = new Element(), chat = new Element();
hello.hidden = false;
form.elements = {mensagem: field};
form.querySelector = () => button;
form.reportValidity = () => true;
const nodes = {"enviar-mensagem": form, "estado-envio": state, mensagens: list};
let now = 0, requests = 0, timer = null;
class Clock extends Date { static now() { return now; } }
const context = {
  document: {documentElement: {lang: "pt-BR"}, getElementById: id => nodes[id], createElement: () => new Element(), querySelector: selector => selector.includes("saudacao") ? hello : chat},
  window: {addEventListener() {}}, location: {href: "http://localhost/", origin: "http://localhost"},
  FormData: class {set() {}}, Intl, Date: Clock, console,
  clearTimeout() {timer = null;}, setTimeout(callback) {timer = callback; return 1;},
  fetch: async () => { requests++; return {status: 429, ok: false, headers: {get: name => name === "content-type" ? "application/json" : "3"}, json: async () => ({erro: "Muitas tentativas.", tentar_em: 3})}; },
};
vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(__dirname, "../../static/chatbot/chat.js"), "utf8"), context);
(async () => {
  field.value = "Minha pergunta <script>texto</script>";
  await form.submit({preventDefault() {}});
  assert.equal(requests, 1);
  assert.equal(field.value, "Minha pergunta <script>texto</script>");
  assert.equal(list.children.length, 0);
  assert.equal(list.hidden, true);
  assert.equal(hello.hidden, false);
  assert.equal(button.disabled, true);
  assert.equal(field.readOnly, false);
  assert.match(state.textContent, /3 s/);
  await form.submit({preventDefault() {}});
  assert.equal(requests, 1);
  now = 3001;
  timer();
  assert.equal(button.disabled, false);
  assert.equal(state.textContent, "");
  assert.equal(requests, 1);
  console.log("OK: 429 restaura texto e tela inicial, respeita espera e nao repete o POST.");

  let polls = 0, delay = null;
  now = 0;
  const support = {
    document: {getElementById: () => ({innerHTML: ""}), visibilityState: "visible"},
    window: {setTimeout(callback, wait) {delay = wait;}},
    Date: Clock, AbortSignal: {timeout() {}}, location: {href: "http://localhost/suporte/"},
    fetch: async () => {polls++; return {status: 429, headers: {get: () => "30"}};},
  };
  vm.createContext(support);
  vm.runInContext(fs.readFileSync(path.join(__dirname, "../../static/chatbot/suporte.js"), "utf8"), support);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(polls, 1);
  assert.equal(delay, 30000);
  await vm.runInContext("consultarSuporte()", support);
  assert.equal(polls, 1);
  now = 30001;
  await vm.runInContext("consultarSuporte()", support);
  assert.equal(polls, 2);
  console.log("OK: polling do suporte respeita Retry-After.");
})().catch(error => {console.error(error); process.exitCode = 1;});
