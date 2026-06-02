"use strict";

// --- Ejemplos de motivo por vertical (botones de respuesta rápida en la demo) ---
const QUICK = {
  dental: ["Quería pedir cita para una limpieza", "Me duele una muela", "Se me ha caído un empaste", "Quiero hablar con una persona"],
  fisio: ["Quería pedir cita", "Me he hecho daño en la espalda", "Información de bonos de sesiones", "Quiero hablar con una persona"],
  veterinario: ["Cita para vacunar al perro", "Mi gato no come", "Mi perro no respira bien", "Quiero hablar con una persona"],
  peluqueria: ["Cita para corte y peinado", "Precio de las mechas", "Cambiar una cita que tengo", "Quiero hablar con una persona"],
};

let sessionId = null;

const el = (id) => document.getElementById(id);
const transcript = el("transcript");
const userInput = el("userInput");
const sendBtn = el("sendBtn");
const micBtn = el("micBtn");

function speak(text) {
  if (!el("voiceToggle").checked || !window.speechSynthesis) return;
  const u = new SpeechSynthesisUtterance(text);
  u.lang = "es-ES";
  u.rate = 1.02;
  const esVoice = speechSynthesis.getVoices().find((v) => v.lang && v.lang.startsWith("es"));
  if (esVoice) u.voice = esVoice;
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(u);
}

function addBubble(text, who) {
  const div = document.createElement("div");
  div.className = `bubble ${who}`;
  const label = who === "bot" ? "Recepción IA" : "Quien llama";
  div.innerHTML = `<span class="who">${label}</span>`;
  div.appendChild(document.createTextNode(text));
  transcript.appendChild(div);
  transcript.scrollTop = transcript.scrollHeight;
}

function setStatus(text, cls) {
  const s = el("status");
  s.textContent = text;
  s.className = `status ${cls}`;
}

function setActive(active) {
  userInput.disabled = !active;
  sendBtn.disabled = !active;
  micBtn.disabled = !active || !("webkitSpeechRecognition" in window || "SpeechRecognition" in window);
}

function renderQuick() {
  const wrap = el("quickReplies");
  wrap.innerHTML = "";
  const items = QUICK[el("vertical").value] || [];
  for (const text of items) {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = text;
    b.onclick = () => sendMessage(text);
    wrap.appendChild(b);
  }
}

async function startCall() {
  transcript.innerHTML = "";
  const res = await fetch("/api/session", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ vertical: el("vertical").value, business_name: el("businessName").value.trim() || "el negocio" }),
  });
  if (!res.ok) { alert("No se pudo iniciar la llamada"); return; }
  const data = await res.json();
  sessionId = data.session_id;
  setStatus("Llamada en curso", "live");
  setActive(true);
  renderQuick();
  addBubble(data.reply, "bot");
  speak(data.reply);
  userInput.focus();
}

async function sendMessage(text) {
  const value = (text || userInput.value).trim();
  if (!value || !sessionId) return;
  addBubble(value, "caller");
  userInput.value = "";
  const res = await fetch("/api/message", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, text: value }),
  });
  if (!res.ok) { alert("Error al enviar"); return; }
  const data = await res.json();
  addBubble(data.reply, "bot");
  speak(data.reply);
  if (data.finished) {
    setStatus("Llamada finalizada · guardada", "ended");
    setActive(false);
    sessionId = null;
    loadCalls();
  }
}

async function loadCalls() {
  const res = await fetch("/api/calls");
  if (!res.ok) return;
  const data = await res.json();
  el("callCount").textContent = data.count;
  const list = el("callsList");
  list.innerHTML = "";
  if (!data.calls.length) {
    list.innerHTML = '<div class="call-empty">Aún no hay llamadas. Pulse «Simular llamada entrante» para ver cómo se capta una.</div>';
    return;
  }
  for (const c of data.calls) {
    const card = document.createElement("div");
    card.className = `call-card${c.urgent ? " urgent" : ""}`;
    const pre = document.createElement("pre");
    pre.textContent = c.whatsapp_message;
    card.appendChild(pre);
    list.appendChild(card);
  }
}

// --- Reconocimiento de voz (opcional, navegadores compatibles) ---
function setupMic() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) return;
  const recog = new SR();
  recog.lang = "es-ES";
  recog.interimResults = false;
  recog.onresult = (e) => {
    const text = e.results[0][0].transcript;
    userInput.value = text;
    sendMessage(text);
  };
  recog.onend = () => micBtn.classList.remove("recording");
  micBtn.onclick = () => {
    micBtn.classList.add("recording");
    try { recog.start(); } catch (_) { micBtn.classList.remove("recording"); }
  };
}

// --- Wiring ---
el("startBtn").onclick = startCall;
el("composer").onsubmit = (e) => { e.preventDefault(); sendMessage(); };
el("vertical").onchange = renderQuick;
if (window.speechSynthesis) speechSynthesis.onvoiceschanged = () => {};
setupMic();
renderQuick();
loadCalls();
