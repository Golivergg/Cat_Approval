const scene = document.querySelector("#scene");
const stage = scene.closest(".stage");
const context = scene.getContext("2d");
const sceneState = document.querySelector("#scene-state");
const paperCount = document.querySelector("#paper-count");
const leaveLabel = document.querySelector("#leave-label");
const chatBubble = document.querySelector("#chat-bubble");
const actionButtons = new Map(
  [...document.querySelectorAll("[data-action]")].map((button) => [button.dataset.action, button]),
);
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

// Each row of the atlas contains one sequence of 512 × 512 frames.
const size = 512;
const neutralPose = { column: 0, row: 0 };
const neutralManPose = { column: 4, row: 0 };
const poseBuffer = document.createElement("canvas");
poseBuffer.width = size;
poseBuffer.height = size;
const poseContext = poseBuffer.getContext("2d");
const actions = {
  pass: { row: 1, key: "p", status: "Passando papel", timing: [100, 100, 110, 115, 115, 180] },
  stamp: { row: 2, key: "c", status: "Carimbando", timing: [100, 135, 95, 160, 100, 130] },
  leave: { row: 3, key: "s", status: "Saindo da mesa", timing: [105, 125, 110, 110, 105, 140] },
  read: { row: 5, key: "l", status: "Lendo", timing: [420, 155, 215, 300, 145, 195] },
};
const shortcuts = new Map(Object.entries(actions).map(([name, action]) => [action.key, name]));
shortcuts.set("r", "mood");

const atlas = new Image();
const queue = [];
let assetsReady = false;
let playing = false;
let stopReading = null;
let frame = null;
let transition = null;
let paperTotal = 0;
let paperLandedAt = -Infinity;
let manAtDesk = false;
let angryIdle = false;
let blinking = false;
let blinkTimeout;
let pointer = null;
let gazeX = 0;
let gazeY = 0;
let renderPending = false;
let chatPhase = "idle";

function drawTile(target, column, row, x = 0, y = 0) {
  target.drawImage(atlas, column * size, row * size, size, size, x, y, size, size);
}

function idlePose() {
  if (manAtDesk) {
    if (blinking) return { column: 5, row: 0, manBlink: true };
    if (Math.hypot(gazeX, gazeY) < 0.22) return neutralManPose;
    return { column: 5, row: 0, eyeColumn: 6, gaze: { x: gazeX, y: gazeY } };
  }
  if (angryIdle) return { column: 2, row: 0, angry: true, blinking, gaze: { x: gazeX, y: gazeY } };
  if (blinking) return { column: 1, row: 0 };
  if (Math.hypot(gazeX, gazeY) < 0.22) return neutralPose;
  return { column: 2, row: 0, gaze: { x: gazeX, y: gazeY } };
}

function drawPose(target, pose) {
  drawTile(target, pose.column, pose.row);
  if (pose.angry) drawAngryEyes(target, pose);
  else if (pose.manBlink) drawManEyelids(target);
  else if (pose.gaze) drawTile(target, pose.eyeColumn ?? 3, 0, pose.gaze.x, pose.gaze.y);
}

function drawManEyelids(target) {
  target.save();
  target.strokeStyle = "#1c120b";
  target.lineCap = "round";
  target.lineWidth = 4;
  target.beginPath();
  target.moveTo(229, 144);
  target.quadraticCurveTo(238, 152, 247, 144);
  target.moveTo(277, 144);
  target.quadraticCurveTo(286, 152, 295, 144);
  target.stroke();
  target.restore();
}

function drawAngryEyes(target, pose) {
  target.save();
  if (!pose.blinking) {
    // Keep the moving pupils under the slanted upper lids.
    target.save();
    target.beginPath();
    target.moveTo(210, 128);
    target.lineTo(251, 142);
    target.lineTo(251, 164);
    target.lineTo(210, 164);
    target.closePath();
    target.moveTo(267, 142);
    target.lineTo(308, 128);
    target.lineTo(308, 164);
    target.lineTo(267, 164);
    target.closePath();
    target.clip();
    drawTile(target, 3, 0, pose.gaze.x * 0.76, 3 + pose.gaze.y * 0.65);
    target.restore();
  }

  target.strokeStyle = "#1c120b";
  target.lineCap = "round";
  target.lineWidth = 5;
  target.beginPath();
  target.moveTo(215, 127);
  target.quadraticCurveTo(232, 133, 246, 140);
  target.moveTo(303, 127);
  target.quadraticCurveTo(286, 133, 272, 140);
  target.stroke();

  if (pose.blinking) {
    target.lineWidth = 4;
    target.beginPath();
    target.moveTo(222, 146);
    target.quadraticCurveTo(232, 154, 241, 148);
    target.moveTo(277, 148);
    target.quadraticCurveTo(286, 154, 296, 146);
    target.stroke();
  }
  target.restore();
}

function drawBlendedPose(pose, opacity) {
  poseContext.clearRect(0, 0, size, size);
  drawPose(poseContext, pose);
  context.globalAlpha = opacity;
  context.drawImage(poseBuffer, 0, 0);
}

function drawTransition(now) {
  const { from, to, startedAt, duration, finish } = transition;
  const progress = Math.max(0, (now - startedAt) / duration);
  if (progress >= 1 || reducedMotion.matches) {
    drawPose(context, to);
    transition = null;
    finish();
    return false;
  }

  const mix = progress * progress * (3 - 2 * progress);
  // Add the weighted poses so opaque areas shared by both frames stay opaque.
  context.save();
  drawBlendedPose(from, 1 - mix);
  context.globalCompositeOperation = "lighter";
  drawBlendedPose(to, mix);
  context.restore();
  return true;
}

function drawPaper(now) {
  if (!paperTotal) return false;

  const column = Math.min(paperTotal, 8) - 1;
  const scale = 0.28;
  const crop = { x: 91, width: 223, height: 344, topSheet: 149 };
  const extraSheets = Math.max(0, paperTotal - 8);
  // Keep the base on the desk and extend the edges beneath the last paper sprite.
  const extraHeight = 106 * extraSheets / (extraSheets + 14);
  const elapsed = Math.max(0, now - paperLandedAt);
  const settling = !reducedMotion.matches && elapsed < 220;
  const lift = settling ? Math.sin(Math.PI * elapsed / 220) * 5 : 0;
  const x = 55;
  const y = 355 - crop.height * scale - extraHeight - lift;
  const sourceX = column * size + crop.x;
  const sourceY = 4 * size;
  const width = crop.width * scale;

  if (extraSheets === 0) {
    context.drawImage(atlas, sourceX, sourceY, crop.width, crop.height, x, y, width, crop.height * scale);
  } else {
    const capHeight = crop.topSheet * scale;
    const base = crop.height - crop.topSheet;
    context.drawImage(atlas, sourceX, sourceY, crop.width, crop.topSheet, x, y, width, capHeight);
    context.drawImage(atlas, sourceX, sourceY + crop.topSheet, crop.width, base,
      x, y + capHeight, width, base * scale + extraHeight);
  }
  return settling;
}

function gazeTarget() {
  if (!pointer) return { x: 0, y: 0 };

  const bounds = scene.getBoundingClientRect();
  const eyeX = manAtDesk ? 262 : 259;
  const eyeY = manAtDesk ? 146 : 143;
  const dx = pointer.x - (bounds.left + bounds.width * eyeX / size);
  const dy = pointer.y - (bounds.top + bounds.height * eyeY / size);
  const reach = Math.max(1, Math.hypot(dx, dy) / 110);
  const strength = manAtDesk ? 0.8 : 1;
  return { x: dx / reach * 0.075 * strength, y: dy / reach * 0.058 * strength };
}

function requestRender() {
  if (!assetsReady || renderPending) return;
  renderPending = true;
  requestAnimationFrame(render);
}

function render(now) {
  renderPending = false;
  context.clearRect(0, 0, size, size);
  let blending = false;
  let tracking = false;

  if (transition) {
    blending = drawTransition(now);
  } else {
    if (frame === null && (!blinking || manAtDesk)) {
      const target = gazeTarget();
      const easing = reducedMotion.matches ? 1 : 0.26;
      gazeX += (target.x - gazeX) * easing;
      gazeY += (target.y - gazeY) * easing;
      tracking = Math.hypot(target.x - gazeX, target.y - gazeY) > 0.08;
    }
    drawPose(context, frame ?? idlePose());
  }

  const settling = drawPaper(now);
  if (blending || tracking || settling) requestRender();
}

function scheduleBlink() {
  blinkTimeout = setTimeout(() => {
    blinking = true;
    requestRender();
    blinkTimeout = setTimeout(() => {
      blinking = false;
      requestRender();
      scheduleBlink();
    }, 145);
  }, 2500 + Math.random() * 2600);
}

const pause = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));

function showFrame(nextFrame) {
  frame = nextFrame;
  const away = frame?.row === actions.leave.row && frame.column >= 3;
  stage.toggleAttribute("data-character-away", manAtDesk || away);
  requestRender();
}

async function blendTo(nextFrame, duration, from = frame ?? idlePose()) {
  if (!reducedMotion.matches) {
    await new Promise((finish) => {
      transition = {
        from,
        to: nextFrame ?? idlePose(),
        startedAt: performance.now(),
        duration,
        finish,
      };
      requestRender();
    });
  }

  showFrame(nextFrame);
}

async function playFrames(action, order) {
  for (const column of order) {
    showFrame({ column, row: action.row });
    await pause(action.timing[column]);
  }
}

async function playReading(action) {
  let column = 0;
  while (!queue.length) {
    await new Promise((resolve) => {
      const finish = () => {
        clearTimeout(timer);
        stopReading = null;
        resolve();
      };
      const timer = setTimeout(finish, action.timing[column]);
      stopReading = finish;
    });
    if (queue.length) return;
    column = (column + 1) % action.timing.length;
    showFrame({ column, row: action.row });
  }
}

function idleStatus() {
  if (manAtDesk) return "Homem na mesa";
  return angryIdle ? "Olhar bravo" : "Em espera";
}

function setActiveAction(name) {
  if (name) stage.dataset.active = name;
  else delete stage.dataset.active;
  renderChatBubble();
}

function setDeskHost(nextManAtDesk) {
  manAtDesk = nextManAtDesk;
  leaveLabel.textContent = manAtDesk ? "Trazer o Miau" : "Sair da mesa";
  scene.setAttribute("aria-label", manAtDesk
    ? "Homem de terno atrás de uma mesa de madeira"
    : "Gato laranja de terno atrás de uma mesa de madeira");
}

async function bringCatBack() {
  const action = actions.leave;
  const button = actionButtons.get("leave");
  const from = idlePose();
  blinking = false;

  setActiveAction("leave");
  sceneState.textContent = "Miau voltando";
  button.classList.add("is-playing");
  setDeskHost(false);
  gazeX = 0;
  gazeY = 0;
  await blendTo({ column: action.timing.length - 1, row: action.row }, 145, from);
  await playFrames(action, [4, 3, 2, 1, 0]);
  await blendTo(null, 125);
  button.classList.remove("is-playing");
}

async function toggleMood(button) {
  const from = idlePose();
  angryIdle = !angryIdle;
  blinking = false;
  button.setAttribute("aria-pressed", String(angryIdle));
  setActiveAction();
  sceneState.textContent = idleStatus();
  await blendTo(null, 170, from);
}

function addPaper() {
  paperTotal += 1;
  paperLandedAt = performance.now();
  paperCount.textContent = paperTotal === 1 ? "1 folha na pilha" : `${paperTotal} folhas na pilha`;
}

async function playQueue() {
  playing = true;
  clearTimeout(blinkTimeout);

  while (queue.length) {
    const name = queue.shift();
    const button = actionButtons.get(name);
    if (manAtDesk) {
      await bringCatBack();
      if (name === "leave") continue;
    }

    if (name === "mood") {
      await toggleMood(button);
      continue;
    }

    const action = actions[name];
    setActiveAction(name);
    sceneState.textContent = action.status;
    button.classList.add("is-playing");
    await blendTo({ column: 0, row: action.row }, 110);
    blinking = false;
    if (name === "read") {
      await playReading(action);
    } else {
      await pause(action.timing[0]);
      const followingFrames = [...action.timing.keys()].slice(1);
      await playFrames(action, followingFrames);
    }

    if (name === "pass") addPaper();
    if (name === "leave") setDeskHost(true);

    gazeX = 0;
    gazeY = 0;
    await blendTo(null, name === "leave" ? 200 : 150);
    button.classList.remove("is-playing");
  }

  setActiveAction();
  sceneState.textContent = idleStatus();
  playing = false;
  scheduleBlink();
}

function enqueue(name) {
  if (actionButtons.get(name).disabled) return;
  if (name === "read" && stage.dataset.active === "read" && !queue.length) return;
  queue.push(name);
  stopReading?.();
  if (assetsReady && !playing) void playQueue();
}

for (const [name, button] of actionButtons) {
  button.addEventListener("click", () => enqueue(name));
}

document.addEventListener("keydown", (event) => {
  const editable = event.target instanceof Element
    && event.target.closest("input, textarea, select, [contenteditable]");
  if (event.defaultPrevented || event.repeat || event.isComposing || editable
    || event.ctrlKey || event.metaKey || event.altKey) return;

  const name = shortcuts.get(event.key.toLowerCase());
  if (!name) return;
  event.preventDefault();
  enqueue(name);
});

window.addEventListener("pointermove", (event) => {
  if (event.pointerType === "touch") return;
  pointer = { x: event.clientX, y: event.clientY };
  requestRender();
});

function centerEyes() {
  pointer = null;
  requestRender();
}

window.addEventListener("pointerout", (event) => {
  if (event.relatedTarget === null) centerEyes();
});
window.addEventListener("blur", centerEyes);
window.addEventListener("resize", requestRender);
window.addEventListener("scroll", requestRender, { passive: true });

atlas.addEventListener("load", () => {
  assetsReady = true;
  requestRender();
  if (queue.length) void playQueue();
  else {
    sceneState.textContent = "Em espera";
    scheduleBlink();
  }
});
atlas.addEventListener("error", () => {
  sceneState.textContent = "Animações indisponíveis";
  queue.length = 0;
  for (const button of actionButtons.values()) button.disabled = true;
});
atlas.src = "sprites.png";

const form = document.querySelector("#composer");
const input = document.querySelector("#chat-input");
const messages = document.querySelector("#messages");
const chatMode = document.querySelector("#chat-mode");
const pendingReplies = [];
const chatPhases = {
  thinking: "Miau está pensando…",
  speaking: "Miau está falando…",
  idle: "Respostas simuladas",
};
const replies = [
  "Estou aqui no balcão! Quer me ver carimbar? Aperte C.",
  "Miau! Cada papel que eu passo aumenta a pilha. Experimente apertar P.",
  "Aperte S para o homem assumir a mesa. Aperte S de novo para eu voltar.",
  "Quer me ver ler? Aperte L. Continuo lendo até você escolher outra ação.",
];
let nextReply = 0;
let replying = false;

function appendMessage(sender, content, fromUser = false) {
  const message = document.createElement("div");
  message.classList.add("message");
  if (fromUser) message.classList.add("user");

  const label = document.createElement("span");
  label.className = "sender";
  label.textContent = sender;

  const text = document.createElement("p");
  text.textContent = content;

  message.append(label, text);
  messages.append(message);
}

function answer(message) {
  const normalized = message.toLocaleLowerCase("pt-BR").normalize("NFD").replace(/\p{M}/gu, "");
  if (/\b(papel|folha|folhas|pilha)\b/.test(normalized)) {
    return "Use P ou clique em Passar papel. A pilha cresce a cada passagem.";
  }
  if (/\b(carimbo|carimbar|carimba)\b/.test(normalized)) return "Aperte C para me ver carimbar.";
  if (/\b(ler|lendo|leitura)\b/.test(normalized)) return "Aperte L para eu começar a ler.";
  if (/\b(sair|voltar|sai|homem)\b/.test(normalized)) {
    return "Use S para alternar entre mim e o homem à mesa.";
  }
  if (/^(oi|ola|bom dia|boa tarde|boa noite)\b/.test(normalized)) return "Olá! Seja bem-vindo ao meu balcão.";
  const reply = replies[nextReply];
  nextReply = (nextReply + 1) % replies.length;
  return reply;
}

function renderChatBubble() {
  const phase = stage.dataset.active === "read" ? "thinking" : chatPhase;
  chatBubble.dataset.phase = phase;
  chatBubble.hidden = phase === "idle";
}

function showChatPhase(phase) {
  chatPhase = phase;
  chatMode.textContent = chatPhases[phase];
  renderChatBubble();
}

async function replyInOrder() {
  replying = true;
  while (pendingReplies.length) {
    const message = pendingReplies.shift();
    showChatPhase("thinking");
    await pause(850);
    appendMessage("Miau", answer(message));
    messages.scrollTop = messages.scrollHeight;
    showChatPhase("speaking");
    await pause(1200);
  }
  showChatPhase("idle");
  replying = false;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;

  appendMessage("Você", message, true);
  pendingReplies.push(message);
  if (!replying) void replyInOrder();
  input.value = "";
  input.focus();
  messages.scrollTop = messages.scrollHeight;
});
