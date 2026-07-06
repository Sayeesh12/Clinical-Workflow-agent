const API_URL = "/chat";

const messagesEl = document.getElementById("messages");
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const sendBtn = document.getElementById("send-btn");
const newChatBtn = document.getElementById("new-chat-btn");
const approvalPanel = document.getElementById("approval-panel");
const approvalMessage = document.getElementById("approval-message");
const approvalPayload = document.getElementById("approval-payload");
const approveBtn = document.getElementById("approve-btn");
const rejectBtn = document.getElementById("reject-btn");

let threadId = null;
let isLoading = false;

function setLoading(loading) {
  isLoading = loading;
  sendBtn.disabled = loading;
  messageInput.disabled = loading;
  approveBtn.disabled = loading;
  rejectBtn.disabled = loading;
}

function scrollToBottom() {
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function appendMessage(role, text, extraClass = "") {
  const wrapper = document.createElement("div");
  wrapper.className = `message ${role} ${extraClass}`.trim();

  const avatar = document.createElement("div");
  avatar.className = "message-avatar";
  avatar.textContent = role === "user" ? "Dr" : "AI";

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.textContent = text;

  wrapper.append(avatar, bubble);
  messagesEl.appendChild(wrapper);
  scrollToBottom();
  return wrapper;
}

function removeElement(element) {
  if (element) {
    element.remove();
  }
}

function showApproval(pending) {
  approvalMessage.textContent = pending.message;
  approvalPayload.textContent = JSON.stringify(pending.payload, null, 2);
  approvalPanel.classList.remove("hidden");
}

function hideApproval() {
  approvalPanel.classList.add("hidden");
  approvalMessage.textContent = "";
  approvalPayload.textContent = "";
}

async function sendChatRequest(body) {
  const response = await fetch(API_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Request failed");
  }

  return data;
}

async function handleChatResponse(data) {
  threadId = data.thread_id;

  if (data.response) {
    appendMessage("assistant", data.response);
  }

  if (data.requires_approval && data.pending_approval) {
    showApproval(data.pending_approval);
  } else {
    hideApproval();
  }
}

async function sendMessage(message) {
  if (!message.trim() || isLoading) {
    return;
  }

  appendMessage("user", message.trim());
  messageInput.value = "";
  messageInput.style.height = "auto";

  const loadingEl = appendMessage("assistant", "Thinking...", "loading");
  setLoading(true);

  try {
    const body = { message: message.trim() };
    if (threadId) {
      body.thread_id = threadId;
    }

    const data = await sendChatRequest(body);
    removeElement(loadingEl);
    await handleChatResponse(data);
  } catch (error) {
    removeElement(loadingEl);
    appendMessage("assistant", error.message, "error");
    hideApproval();
  } finally {
    setLoading(false);
    messageInput.focus();
  }
}

async function sendApproval(decision) {
  if (!threadId || isLoading) {
    return;
  }

  const label = decision === "approved" ? "Approved" : "Rejected";
  appendMessage("user", `[${label} action]`);

  const loadingEl = appendMessage("assistant", "Processing...", "loading");
  setLoading(true);
  hideApproval();

  try {
    const data = await sendChatRequest({
      thread_id: threadId,
      approval_response: decision,
    });
    removeElement(loadingEl);
    await handleChatResponse(data);
  } catch (error) {
    removeElement(loadingEl);
    appendMessage("assistant", error.message, "error");
  } finally {
    setLoading(false);
  }
}

function startNewChat() {
  threadId = null;
  hideApproval();
  messagesEl.innerHTML = `
    <div class="message assistant">
      <div class="message-avatar" aria-hidden="true">AI</div>
      <div class="message-bubble">
        Hello, Doctor. I can search patients, retrieve prescriptions,
        look up hospital SOPs, schedule appointments, and draft emails.
        Sensitive actions require your approval before execution.
      </div>
    </div>
  `;
  messageInput.focus();
}

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(messageInput.value);
});

messageInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendMessage(messageInput.value);
  }
});

messageInput.addEventListener("input", () => {
  messageInput.style.height = "auto";
  messageInput.style.height = `${messageInput.scrollHeight}px`;
});

approveBtn.addEventListener("click", () => sendApproval("approved"));
rejectBtn.addEventListener("click", () => sendApproval("rejected"));
newChatBtn.addEventListener("click", startNewChat);

messageInput.focus();
