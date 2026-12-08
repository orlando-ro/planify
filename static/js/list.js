let latestRequestId = 0;

export function initListTasks() {
    const searchInput = document.getElementById("search-tasks");
    const statusSelect = document.getElementById("filter-status");
    const prioritySelect = document.getElementById("filter-priority");
    const categorySelect = document.getElementById("filter-category");
    const sortSelect = document.getElementById("sort-tasks");

    const reload = () =>
        loadTasks({
            status: statusSelect ? statusSelect.value : "",
            priority: prioritySelect ? prioritySelect.value : "",
            category_id: categorySelect ? categorySelect.value : "",
            q: searchInput ? searchInput.value.trim() : "",
            sort: sortSelect ? sortSelect.value : "recent",
        });

    if (searchInput) {
        searchInput.addEventListener("input", reload);
    }

    if (statusSelect) {
        statusSelect.addEventListener("change", reload);
    }

    if (prioritySelect) {
        prioritySelect.addEventListener("change", reload);
    }

    if (categorySelect) {
        categorySelect.addEventListener("change", reload);
    }

    if (sortSelect) {
        sortSelect.addEventListener("change", reload);
    }

    document.addEventListener("taskCreated", reload);
    document.addEventListener("tasksUpdated", reload);

    reload();
}

export async function loadTasks({ status = "", priority = "", category_id = "", q = "", sort = "recent" } = {}) {
    const container = document.getElementById("task-list");
    const countElement = document.getElementById("task-count");

    if (!container) return;

    const requestId = ++latestRequestId;
    const params = new URLSearchParams();
    if (status) params.append("status", status);
    if (priority) params.append("priority", priority);
    if (category_id) params.append("category_id", category_id);
    if (q) params.append("q", q);
    if (sort) params.append("sort", sort);

    const queryString = params.toString();
    const url = queryString ? `/api/tasks?${queryString}` : "/api/tasks";

    try {
        const response = await fetch(url);
        if (requestId !== latestRequestId) return;

        if (!response.ok) {
            container.innerHTML = `<p class="empty-state">No se pudieron cargar las tareas.</p>`;
            return;
        }

        const tasks = await response.json();
        if (requestId !== latestRequestId) return;

        if (countElement) {
            countElement.textContent = `(${tasks.length})`;
        }

        if (tasks.length === 0) {
            container.innerHTML = `<p class="empty-state">No hay tareas para mostrar.</p>`;
            return;
        }

        container.innerHTML = tasks.map(renderTaskCard).join("");
        document.dispatchEvent(new CustomEvent("tasksRendered", { detail: tasks }));
    } catch {
        if (requestId !== latestRequestId) return;
        container.innerHTML = `<p class="empty-state">Error de conexión al cargar las tareas.</p>`;
    }
}

function renderTaskCard(task) {
    const priorityClass = `badge-${task.priority.toLowerCase()}`;
    const completedClass = task.status === "Completada" ? "task-completed" : "";
    const overdueClass = task.is_overdue === true ? "task-overdue" : "";
    const dueDateHtml = task.due_date
        ? `<span class="task-date">Vence: ${escapeHtml(task.due_date)}</span>`
        : "";
    const descriptionHtml = task.description
        ? `<p class="task-desc">${escapeHtml(task.description)}</p>`
        : "";
    const categoryBadgeHtml = task.category_name
        ? `<span class="badge badge-category">${escapeHtml(task.category_name)}</span>`
        : "";
    const overdueBadgeHtml = task.is_overdue === true
        ? `<span class="badge badge-overdue">Vencida</span>`
        : "";

    return `
        <article class="task-item ${completedClass} ${overdueClass}" data-task-id="${task.id}">
            <div class="task-body">
                <div class="task-title-row">
                    <h3>${escapeHtml(task.title)}</h3>
                    <span class="badge ${priorityClass}">${escapeHtml(task.priority)}</span>
                    <span class="badge badge-status">${escapeHtml(task.status)}</span>
                    ${categoryBadgeHtml}
                    ${overdueBadgeHtml}
                </div>
                ${descriptionHtml}
                <div class="task-meta">
                    ${dueDateHtml}
                </div>
            </div>
            <div class="task-actions" data-task-id="${task.id}"></div>
        </article>
    `;
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}
