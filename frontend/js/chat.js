function showToast(message, type = "info", duration = 4000) {
    const container = document.getElementById("toastContainer");
    if (!container) return;

    const icons = { success: "✅", error: "❌", warning: "⚠️", info: "ℹ️" };
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <span class="toast-icon">${icons[type] || "ℹ️"}</span>
        <span class="toast-message"></span>
        <button class="toast-close">×</button>
    `;
    toast.querySelector(".toast-message").textContent = message;

    const removeToast = () => {
        toast.classList.add("removing");
        setTimeout(() => toast.remove(), 300);
    };

    toast.querySelector(".toast-close").addEventListener("click", removeToast);
    container.appendChild(toast);
    setTimeout(removeToast, duration);
}

const API_URL = "http://127.0.0.1:5000/api/analyze";

const chatWindow = document.getElementById("chatWindow");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const chatStatus = document.getElementById("chatStatus");

function addMessage(content, sender) {
    const messageDiv = document.createElement("div");
    messageDiv.className = `message ${sender}-message`;

    const contentDiv = document.createElement("div");
    contentDiv.className = "message-content";

    if (typeof content === "object") {
        contentDiv.innerHTML = formatRequirement(content);
    } else {
        contentDiv.textContent = content;
    }

    messageDiv.appendChild(contentDiv);
    chatWindow.appendChild(messageDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

function formatRequirement(req) {
    const acceptanceList = (req.acceptance_criteria && req.acceptance_criteria.length > 0)
        ? `<strong>📋 Acceptance Criteria:</strong><ul class="criteria-list">${req.acceptance_criteria.map(c => `<li>${escapeHtml(c)}</li>`).join("")}</ul>`
        : "";

    const depsList = (req.dependencies && req.dependencies.length > 0)
        ? `<strong>🔗 Dependencies:</strong><ul class="criteria-list">${req.dependencies.map(d => `<li>${escapeHtml(d)}</li>`).join("")}</ul>`
        : "";

    return `
        <strong>✅ Requirement Generated</strong><br><br>
        <strong>Title:</strong> ${escapeHtml(req.title || "N/A")}<br>
        <strong>Type:</strong> ${escapeHtml(req.type || "N/A")} |
        <strong>Priority:</strong> <span class="priority-${(req.priority || '').toLowerCase()}">${escapeHtml(req.priority || "N/A")}</span><br>
        <strong>Module:</strong> ${escapeHtml(req.module || "N/A")} |
        <strong>Actor:</strong> ${escapeHtml(req.actor || "N/A")}<br><br>
        <strong>📝 Description:</strong><br>${escapeHtml(req.description || "N/A")}<br><br>
        ${acceptanceList}
        ${depsList}
        ${req.formalization ? `<strong>🔬 Formal Specification (JML):</strong><pre class="jml-spec">${escapeHtml(req.formalization)}</pre>` : ""}
    `;
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = String(text);
    return div.innerHTML;
}

function setStatus(message, type = "") {
    chatStatus.textContent = message;
    chatStatus.className = `chat-status ${type}`;
}

async function sendMessage() {
    const message = userInput.value.trim();

    if (!message) {
        showToast("Please enter a message", "warning");
        return;
    }

    if (message.length > 2000) {
        showToast("Message too long (max 2000 characters)", "warning");
        return;
    }

    addMessage(message, "user");
    userInput.value = "";
    sendBtn.disabled = true;
    sendBtn.innerHTML = '<span class="spinner"></span>Sending...';
    setStatus("AI is processing your request...", "loading");

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: message })
        });

        const data = await response.json();

        if (!response.ok) {
            const errMsg = data.message || data.error || "Server error";
            addMessage(`❌ Error: ${errMsg}`, "ai");
            setStatus("Failed to process request", "error");
            showToast(errMsg, "error");
        } else if (data.success && data.data) {
            addMessage(data.data, "ai");
            setStatus("✅ Requirement generated successfully", "");
            if (data.data.saved) {
                showToast("Requirement saved to database", "success");
            } else {
                showToast("AI worked but database save failed", "warning");
            }
        } else {
            addMessage("⚠️ Unexpected response from server", "ai");
            setStatus("Unexpected response", "error");
            showToast("Unexpected response from server", "warning");
        }
    } catch (error) {
        addMessage(`❌ Connection error: ${error.message}`, "ai");
        setStatus("Cannot connect to backend. Is the server running?", "error");
        showToast("Cannot connect to backend server", "error");
    } finally {
        sendBtn.disabled = false;
        sendBtn.textContent = "Send";
        userInput.focus();
    }
}

sendBtn.addEventListener("click", sendMessage);

userInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

userInput.focus();
