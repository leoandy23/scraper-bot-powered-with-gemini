/**
 * chat.js — Handles the chat window interactions.
 *
 * Responsibilities:
 * - Submit user messages via fetch to POST /chat/message
 * - Render user and bot message bubbles in the chat area
 * - Show/remove a typing indicator while waiting for the response
 * - Auto-scroll to the latest message
 * - Handle the "Clear conversation" reset button
 */

const chatForm = document.getElementById('chat-form');
const chatInput = document.getElementById('chat-input');
const chatMessages = document.getElementById('chat-messages');
const chatSendBtn = document.getElementById('chat-send-btn');
const chatResetBtn = document.getElementById('chat-reset-btn');

if (chatForm) {
  chatForm.addEventListener('submit', handleSubmit);
}

if (chatResetBtn) {
  chatResetBtn.addEventListener('click', handleReset);
}

// ── Event handlers ────────────────────────────────────────────────────

async function handleSubmit(event) {
  event.preventDefault();

  const message = chatInput.value.trim();
  if (!message) return;

  appendMessage(message, 'user');
  chatInput.value = '';
  setInputDisabled(true);

  const typingId = showTypingIndicator();

  try {
    const response = await fetch('/chat/message', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message }),
    });

    const data = await response.json();
    removeTypingIndicator(typingId);

    if (data.error) {
      appendMessage(data.error, 'bot', true);
    } else {
      appendMessage(data.reply, 'bot');
    }
  } catch {
    removeTypingIndicator(typingId);
    appendMessage('Connection error. Please try again.', 'bot', true);
  } finally {
    setInputDisabled(false);
    chatInput.focus();
  }
}

function handleReset() {
  // Keep only the initial greeting bubble
  const allBubbles = chatMessages.querySelectorAll('.message-bubble');
  allBubbles.forEach((bubble, index) => {
    if (index > 0) bubble.remove();
  });
}

// ── DOM helpers ───────────────────────────────────────────────────────

/**
 * Append a message bubble to the chat area.
 * @param {string} text - The message content.
 * @param {'user'|'bot'} sender - Who sent the message.
 * @param {boolean} isError - Whether this is an error message.
 */
function appendMessage(text, sender, isError = false) {
  const bubble = document.createElement('div');
  bubble.className = [
    'message-bubble',
    `message-${sender}`,
    isError ? 'message-error' : '',
  ]
    .filter(Boolean)
    .join(' ');

  bubble.textContent = text;
  chatMessages.appendChild(bubble);
  scrollToBottom();
}

/**
 * Insert an animated typing indicator and return its DOM id.
 * @returns {string} The unique id of the indicator element.
 */
function showTypingIndicator() {
  const id = `typing-${Date.now()}`;
  const indicator = document.createElement('div');
  indicator.id = id;
  indicator.className = 'message-bubble message-bot';
  indicator.innerHTML =
    '<div class="typing-dots"><span></span><span></span><span></span></div>';
  chatMessages.appendChild(indicator);
  scrollToBottom();
  return id;
}

/** Remove the typing indicator by its id. */
function removeTypingIndicator(id) {
  document.getElementById(id)?.remove();
}

/** Enable or disable the input field and send button. */
function setInputDisabled(disabled) {
  chatInput.disabled = disabled;
  chatSendBtn.disabled = disabled;
}

/** Scroll the messages container to the very bottom. */
function scrollToBottom() {
  chatMessages.scrollTop = chatMessages.scrollHeight;
}
