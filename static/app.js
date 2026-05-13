const API_URL = "http://127.0.0.1:8000";

function addMessage(text, type) {
  const chat = document.getElementById("chat");

  const row = document.createElement("div");
  row.className = `msg-row ${type}`;

  if (type === "bot") {
    const av = document.createElement("div");
    av.className = "msg-avatar";
    av.textContent = "🎓";
    row.appendChild(av);
  }

  const msg = document.createElement("div");
  msg.className = `msg ${type}`;
  msg.textContent = text;
  row.appendChild(msg);

  chat.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
}

function showTyping() {
  const chat = document.getElementById("chat");
  const row = document.createElement("div");
  row.className = "msg-row bot";
  row.id = "typing-row";

  const av = document.createElement("div");
  av.className = "msg-avatar";
  av.textContent = "🎓";

  const bubble = document.createElement("div");
  bubble.className = "msg bot typing";
  bubble.innerHTML = "<span></span><span></span><span></span>";

  row.appendChild(av);
  row.appendChild(bubble);
  chat.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
}

function removeTyping() {
  const el = document.getElementById("typing-row");
  if (el) el.remove();
}

async function sendMessage() {
  const input = document.getElementById("input");
  const btn   = document.getElementById("btn-send");
  const text  = input.value.trim();
  if (!text) return;

  addMessage(text, "user");
  input.value = "";
  btn.disabled = true;
  showTyping();

  try {
    const res = await fetch(`${API_URL}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pregunta: text })
    });

    const data = await res.json();
    removeTyping();

    if (res.status === 429) {
      addMessage("Has enviado demasiadas preguntas. Espera un momento antes de continuar.", "bot");
    } else if (res.ok) {
      addMessage(data.respuesta, "bot");
    } else {
      addMessage("Error: " + (data.detail || "algo salió mal"), "bot");
    }
  } catch (err) {
    removeTyping();
    addMessage("No se pudo conectar con el servidor. ¿Está corriendo uvicorn?", "bot");
  } finally {
    btn.disabled = false;
    input.focus();
  }
}

async function resetChat() {
  try {
    const res = await fetch(`${API_URL}/reset`, { method: "POST" });
    if (res.status === 429) {
      addMessage("Demasiadas solicitudes. Espera un momento.", "bot");
      return;
    }
  } catch (e) {}
  document.getElementById("chat").innerHTML = "";
  addMessage("Sesión reiniciada. ¿En qué puedo ayudarte?", "bot");
}

// Enviar con Enter
document.getElementById("input").addEventListener("keydown", function(e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

// Mensaje de bienvenida
addMessage("¡Hola! Soy AcadBot, tu asistente académico. Puedes preguntarme sobre el contenido de los cursos disponibles. ¿En qué te puedo ayudar?", "bot");