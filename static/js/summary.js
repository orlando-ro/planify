let latestSummaryRequestId = 0;

export function initSummary() {
    const panel = document.getElementById("summary-panel");
    if (!panel) return;

    const refresh = () => loadSummary();

    document.addEventListener("taskCreated", refresh);
    document.addEventListener("tasksUpdated", refresh);
    document.addEventListener("tasksRendered", refresh);
    document.addEventListener("categoriesUpdated", refresh);

    loadSummary();
}

export async function loadSummary() {
    const totalEl = document.getElementById("metric-total");
    const pendingEl = document.getElementById("metric-pending");
    const completedEl = document.getElementById("metric-completed");
    const overdueEl = document.getElementById("metric-overdue");
    const progressEl = document.getElementById("metric-progress");
    const progressBarEl = document.getElementById("metric-progress-bar");

    if (!totalEl) return null;

    const requestId = ++latestSummaryRequestId;

    try {
        const response = await fetch("/api/tasks/summary");
        if (requestId !== latestSummaryRequestId) return null;
        if (!response.ok) return null;

        const data = await response.json();
        if (requestId !== latestSummaryRequestId) return null;

        const total = Number(data.total ?? 0);
        const pending = Number(data.pending ?? 0);
        const completed = Number(data.completed ?? 0);
        const overdue = Number(data.overdue ?? 0);
        const progressPercent = Math.max(0, Math.min(100, Number(data.progress_percent ?? 0)));

        totalEl.textContent = String(total);
        if (pendingEl) pendingEl.textContent = String(pending);
        if (completedEl) completedEl.textContent = String(completed);
        if (overdueEl) overdueEl.textContent = String(overdue);
        if (progressEl) progressEl.textContent = `${progressPercent}%`;
        if (progressBarEl) {
            progressBarEl.style.width = `${progressPercent}%`;
            const track = progressBarEl.parentElement;
            if (track && track.getAttribute("role") === "progressbar") {
                track.setAttribute("aria-valuenow", String(progressPercent));
            }
        }

        return data;
    } catch {
        return null;
    }
}
