let todos = [];

// Load all tasks (still JSON-based for bulk fetch)
async function loadTodos() {
  try {
    const resp = await authFetch("tasks/");
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || "Failed to load tasks");

    todos = data;
    renderTodos();

  } catch (error) {
    showNotification("❌ " + error.message, "error");
  }
}

// Add a new task (now returns rendered HTML snippet)
async function addTodo() {
  const title = document.getElementById("todo-input").value.trim();
  const priority = document.getElementById("todo-priority").value;
  const dueDate = document.getElementById("todo-date").value;

  if (!title) return;

  try {
    const resp = await authFetch("tasks/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, priority, due_date: dueDate })
    });

    if (!resp.ok) {
      const errData = await resp.json();
      throw new Error(errData.detail || "Failed to add task");
    }

    const html = await resp.text();

    // Append new task <li> to the list
    const todoList = document.getElementById("todo-list");
    todoList.insertAdjacentHTML("beforeend", html);

    // Reset form inputs
    document.getElementById("todo-input").value = "";
    document.getElementById("todo-date").value = "";

    showNotification("✅ Task added successfully!", "success");

  } catch (error) {
    showNotification("❌ " + error.message, "error");
  }
}

// Render tasks (initial full load uses JSON)
function renderTodos() {
  const todoList = document.getElementById("todo-list");
  if (todos.length === 0) {
    todoList.innerHTML = "<li>No tasks yet.</li>";
    return;
  }

  todoList.innerHTML = todos.map(todo => `
    <li class="todo-item ${todo.status}" data-id="${todo.id}">
      <input type="checkbox" onchange="toggleTodo(${todo.id})"
             ${todo.status === "completed" ? "checked" : ""}>
      <span>
        ${todo.title}
        ${todo.due_date ? `<small>(Due: ${new Date(todo.due_date).toLocaleDateString()})</small>` : ""}
      </span>
      <span class="priority ${todo.priority}">${todo.priority}</span>
      <button onclick="deleteTodo(${todo.id})">×</button>
    </li>
  `).join("");
}

// Toggle task status (returns HTML snippet)
async function toggleTodo(id) {
  try {
    const resp = await authFetch(`tasks/${id}/update_status/`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({})
    });

    if (!resp.ok) {
      const errData = await resp.json();
      throw new Error(errData.detail || "Failed to update task");
    }

    const html = await resp.text();

    // Replace existing <li>
    const li = document.querySelector(`#todo-list li[data-id="${id}"]`);
    if (li) li.outerHTML = html;

  } catch (error) {
    showNotification("❌ " + error.message, "error");
  }
}

// Delete a task
async function deleteTodo(id) {
  try {
    const resp = await authFetch(`tasks/${id}/`, { method: "DELETE" });
    if (!resp.ok) throw new Error("Failed to delete task");

    const li = document.querySelector(`#todo-list li[data-id="${id}"]`);
    if (li) li.remove();

    showNotification("🗑 Task deleted", "info");

  } catch (error) {
    showNotification("❌ " + error.message, "error");
  }
}
