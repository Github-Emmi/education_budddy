// =======================
// Q&A API Functions
// =======================

// Trigger QA task
async function triggerQA(question, context = "") {
  try {
    const resp = await authFetch("qa/ask/", {
      method: "POST",
      body: JSON.stringify({ question, context })
    });
    const data = await resp.json();

    if (!resp.ok) {
      throw new Error(data.detail || "Failed to start Q&A");
    }

    return data.task_id;
  } catch (error) {
    console.error("Error starting QA:", error);
    throw error;
  }
}

// Poll Celery task result
async function pollForAnswer(taskId, interval = 2000, timeout = 60000) {
  const start = Date.now();
  while (Date.now() - start < timeout) {
    const resp = await authFetch(`tasks/${taskId}/`);
    const data = await resp.json();

    if (data.state === "SUCCESS" && data.result) {
      return data.result;
    }

    if (data.state === "FAILURE") {
      throw new Error("Task failed");
    }

    await new Promise(r => setTimeout(r, interval));
  }
  throw new Error("Q&A poll timeout");
}

// =======================
// UI Handlers
// =======================
async function askQuestion() {
  const input = document.getElementById("qa-input");
  const question = input.value.trim();
  if (!question) return;

  addMessage("user", question);
  input.value = "";

  addMessage("ai", '<div class="spinner"></div> Thinking...', "typing");

  try {
    // Step 1: trigger Celery
    const taskId = await triggerQA(question);

    // Step 2: poll until ready
    const result = await pollForAnswer(taskId);

    removeMessage("typing");
    addMessage(
      "ai",
      `✅ <strong>${result.answer}</strong><br><small>Confidence: ${(result.confidence * 100).toFixed(1)}%</small>`
    );

  } catch (error) {
    removeMessage("typing");
    addMessage("ai", "❌ " + error.message);
  }
}

// =======================
// Chat UI Helpers
// =======================
function addMessage(sender, content, id = null) {
  const container = document.getElementById("qa-messages");
  const div = document.createElement("div");
  div.className = `qa-message ${sender}`;
  if (id) div.dataset.id = id;
  div.innerHTML = `<div class="qa-message-bubble">${content}</div>`;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

function removeMessage(id) {
  const msg = document.querySelector(`[data-id="${id}"]`);
  if (msg) msg.remove();
}
