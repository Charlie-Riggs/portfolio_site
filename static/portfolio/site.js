const panel = document.querySelector("#portfolio-chat");
const toggle = document.querySelector(".chat-toggle");
const form = panel.querySelector(".chat-form");
const question = form.querySelector("#question");
const log = panel.querySelector(".chat-log");
const send = form.querySelector("button");
const prompts = panel.querySelector(".chat-prompts");
let opener = toggle;

function closeChat() {
  panel.hidden = true;
  toggle.hidden = false;
  toggle.setAttribute("aria-expanded", "false");
  opener.focus();
}

document.querySelectorAll("[data-open-chat]").forEach((button) => {
  button.addEventListener("click", () => {
    opener = button;
    panel.hidden = false;
    toggle.hidden = true;
    toggle.setAttribute("aria-expanded", "true");
    question.focus();
  });
});
panel.querySelector(".chat-close").addEventListener("click", closeChat);
panel.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeChat();
});
prompts.addEventListener("click", (event) => {
  const suggestion = event.target.closest("[data-question]");
  if (!suggestion || send.disabled) return;
  question.value = suggestion.dataset.question;
  form.requestSubmit();
});

function addMessage(text, type) {
  const message = document.createElement("p");
  message.className = `chat-${type}`;
  message.textContent = text;
  log.appendChild(message);
  log.scrollTop = log.scrollHeight;
  return message;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = question.value.trim();
  if (text.length < 2 || send.disabled) return;
  addMessage(text, "question");
  const reply = addMessage("Looking through the portfolio…", "reply");
  send.disabled = true;
  prompts.hidden = true;
  question.value = "";
  try {
    const response = await fetch(form.action, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": form.elements.csrfmiddlewaretoken.value,
      },
      body: JSON.stringify({question: text}),
    });
    const data = await response.json();
    reply.textContent = response.ok ? data.answer : data.error || "Please try again.";
    for (const source of data.sources || []) {
      const link = document.createElement("a");
      link.href = source.url;
      link.textContent = source.title;
      reply.appendChild(link);
    }
  } catch {
    reply.textContent = "The assistant is temporarily unavailable. Please try again.";
    if (!question.value) question.value = text;
  } finally {
    send.disabled = false;
    log.scrollTop = log.scrollHeight;
    if (!panel.hidden) question.focus();
  }
});
