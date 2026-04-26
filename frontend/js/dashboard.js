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

const API_BASE = "http://127.0.0.1:5000/api";

const statTotal = document.getElementById("statTotal");
const statP0 = document.getElementById("statP0");
const statP1 = document.getElementById("statP1");
const statP2 = document.getElementById("statP2");
const requirementsBody = document.getElementById("requirementsBody");
const detailsSection = document.getElementById("detailsSection");
const detailsContent = document.getElementById("detailsContent");
const refreshBtn = document.getElementById("refreshBtn");

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = String(text == null ? "" : text);
    return div.innerHTML;
}

function formatDate(isoString) {
    if (!isoString) return "—";
    try {
        const d = new Date(isoString);
        return d.toLocaleDateString("en-US", {
            month: "short", day: "numeric", year: "numeric"
        });
    } catch {
        return isoString;
    }
}

function getBadge(value) {
    if (!value) return "—";
    const cls = `badge badge-${value.toString().toLowerCase().replace(/\s+/g, "-")}`;
    return `<span class="${cls}">${escapeHtml(value)}</span>`;
}

async function loadStats() {
    try {
        const res = await fetch(`${API_BASE}/stats`);
        const data = await res.json();

        if (data.success && data.stats) {
            statTotal.textContent = data.stats.total || 0;
            statP0.textContent = data.stats.by_priority.P0 || 0;
            statP1.textContent = data.stats.by_priority.P1 || 0;
            statP2.textContent = data.stats.by_priority.P2 || 0;
        }
    } catch (error) {
        console.error("Failed to load stats:", error);
    }
}

async function loadRequirements() {
    requirementsBody.innerHTML = `<tr><td colspan="7" class="empty-row">Loading requirements...</td></tr>`;

    try {
        const res = await fetch(`${API_BASE}/requirements`);
        const data = await res.json();

        if (!data.success || !data.data) {
            requirementsBody.innerHTML = `<tr><td colspan="7" class="empty-row">Failed to load requirements</td></tr>`;
            return;
        }

        if (data.data.length === 0) {
            requirementsBody.innerHTML = `<tr><td colspan="7" class="empty-row">No requirements yet. Use the Chat to create one!</td></tr>`;
            return;
        }

        requirementsBody.innerHTML = data.data.map(req => `
            <tr data-id="${req.id}" onclick="showDetails(${req.id})">
                <td>#${escapeHtml(req.id)}</td>
                <td>${escapeHtml(req.title)}</td>
                <td>${getBadge(req.type)}</td>
                <td>${getBadge(req.priority)}</td>
                <td>${escapeHtml(req.module || "—")}</td>
                <td>${getBadge(req.status)}</td>
                <td>${formatDate(req.created_at)}</td>
            </tr>
        `).join("");
    } catch (error) {
        requirementsBody.innerHTML = `<tr><td colspan="7" class="empty-row">Cannot connect to backend. Is the server running?</td></tr>`;
        console.error("Failed to load requirements:", error);
    }
}

async function showDetails(reqId) {
    try {
        const res = await fetch(`${API_BASE}/requirements/${reqId}`);
        const data = await res.json();

        if (!data.success || !data.data) {
            showToast("Failed to load requirement details", "error");
            return;
        }

        const r = data.data;

        let acceptanceCriteria = [];
        let dependencies = [];
        try {
            if (r.acceptance_criteria && typeof r.acceptance_criteria === "string") {
                acceptanceCriteria = JSON.parse(r.acceptance_criteria);
            } else if (Array.isArray(r.acceptance_criteria)) {
                acceptanceCriteria = r.acceptance_criteria;
            }
        } catch {}
        try {
            if (r.dependencies && typeof r.dependencies === "string") {
                dependencies = JSON.parse(r.dependencies);
            } else if (Array.isArray(r.dependencies)) {
                dependencies = r.dependencies;
            }
        } catch {}

        const acceptanceHtml = acceptanceCriteria.length > 0
            ? `<div class="detail-item detail-full">
                <div class="detail-label">📋 Acceptance Criteria</div>
                <div class="detail-value"><ul class="criteria-list">${acceptanceCriteria.map(c => `<li>${escapeHtml(c)}</li>`).join("")}</ul></div>
               </div>`
            : "";

        const depsHtml = dependencies.length > 0
            ? `<div class="detail-item detail-full">
                <div class="detail-label">🔗 Dependencies</div>
                <div class="detail-value"><ul class="criteria-list">${dependencies.map(d => `<li>${escapeHtml(d)}</li>`).join("")}</ul></div>
               </div>`
            : "";

        detailsContent.innerHTML = `
            <div class="detail-item">
                <div class="detail-label">ID</div>
                <div class="detail-value">#${escapeHtml(r.id)}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Type</div>
                <div class="detail-value">${getBadge(r.type)}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Priority</div>
                <div class="detail-value">${getBadge(r.priority)}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Status</div>
                <div class="detail-value">${getBadge(r.status)}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Module</div>
                <div class="detail-value">${escapeHtml(r.module || "—")}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Actor</div>
                <div class="detail-value">${escapeHtml(r.actor || "—")}</div>
            </div>
            <div class="detail-item detail-full">
                <div class="detail-label">Title</div>
                <div class="detail-value">${escapeHtml(r.title)}</div>
            </div>
            <div class="detail-item detail-full">
                <div class="detail-label">Description</div>
                <div class="detail-value">${escapeHtml(r.description)}</div>
            </div>
            ${acceptanceHtml}
            ${depsHtml}
            ${r.formalization ? `
            <div class="detail-item detail-formalization">
                <div class="detail-label">🔬 JML Formal Specification</div>
                <div class="detail-value">${escapeHtml(r.formalization)}</div>
            </div>` : ""}
            <div class="detail-item">
                <div class="detail-label">Created</div>
                <div class="detail-value">${formatDate(r.created_at)}</div>
            </div>
        `;

        detailsSection.style.display = "block";
        detailsSection.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (error) {
        showToast("Cannot load details: " + error.message, "error");
    }
}

async function refreshDashboard() {
    refreshBtn.disabled = true;
    refreshBtn.textContent = "🔄 Refreshing...";

    await Promise.all([loadStats(), loadRequirements()]);

    refreshBtn.disabled = false;
    refreshBtn.textContent = "🔄 Refresh";
}

refreshBtn.addEventListener("click", refreshDashboard);

window.showDetails = showDetails;

refreshDashboard();

setInterval(refreshDashboard, 30000);

const searchInput = document.getElementById("searchInput");
const priorityFilter = document.getElementById("priorityFilter");
const typeFilter = document.getElementById("typeFilter");
const statusFilter = document.getElementById("statusFilter");
const clearFiltersBtn = document.getElementById("clearFiltersBtn");

let searchDebounceTimer = null;

function buildFilterQuery() {
    const params = new URLSearchParams();
    if (priorityFilter.value) params.append("priority", priorityFilter.value);
    if (typeFilter.value) params.append("type", typeFilter.value);
    if (statusFilter.value) params.append("status", statusFilter.value);
    if (searchInput.value.trim()) params.append("search", searchInput.value.trim());
    return params.toString();
}

async function loadFilteredRequirements() {
    requirementsBody.innerHTML = `<tr><td colspan="7" class="empty-row">Loading...</td></tr>`;

    try {
        const query = buildFilterQuery();
        const url = query ? `${API_BASE}/requirements?${query}` : `${API_BASE}/requirements`;
        const res = await fetch(url);
        const data = await res.json();

        if (!data.success || !data.data) {
            requirementsBody.innerHTML = `<tr><td colspan="7" class="empty-row">Failed to load</td></tr>`;
            return;
        }

        if (data.data.length === 0) {
            requirementsBody.innerHTML = `<tr><td colspan="7" class="empty-row">No requirements match the current filters</td></tr>`;
            return;
        }

        requirementsBody.innerHTML = data.data.map(req => `
            <tr data-id="${req.id}" onclick="showDetails(${req.id})">
                <td>#${escapeHtml(req.id)}</td>
                <td>${escapeHtml(req.title)}</td>
                <td>${getBadge(req.type)}</td>
                <td>${getBadge(req.priority)}</td>
                <td>${escapeHtml(req.module || "—")}</td>
                <td>${getBadge(req.status)}</td>
                <td>${formatDate(req.created_at)}</td>
            </tr>
        `).join("");
    } catch (error) {
        requirementsBody.innerHTML = `<tr><td colspan="7" class="empty-row">Cannot connect to backend</td></tr>`;
    }
}

priorityFilter.addEventListener("change", loadFilteredRequirements);
typeFilter.addEventListener("change", loadFilteredRequirements);
statusFilter.addEventListener("change", loadFilteredRequirements);

searchInput.addEventListener("input", () => {
    clearTimeout(searchDebounceTimer);
    searchDebounceTimer = setTimeout(loadFilteredRequirements, 400);
});

clearFiltersBtn.addEventListener("click", () => {
    searchInput.value = "";
    priorityFilter.value = "";
    typeFilter.value = "";
    statusFilter.value = "";
    loadFilteredRequirements();
});

let priorityChartInstance = null;
let typeChartInstance = null;

function renderPriorityChart(stats) {
    const ctx = document.getElementById("priorityChart");
    if (!ctx) return;

    const data = {
        labels: ["Critical (P0)", "High (P1)", "Low (P2)"],
        datasets: [{
            data: [
                stats.by_priority.P0 || 0,
                stats.by_priority.P1 || 0,
                stats.by_priority.P2 || 0
            ],
            backgroundColor: ["#dc2626", "#ea580c", "#16a34a"],
            borderColor: "#ffffff",
            borderWidth: 3
        }]
    };

    if (priorityChartInstance) {
        priorityChartInstance.data = data;
        priorityChartInstance.update();
        return;
    }

    priorityChartInstance = new Chart(ctx, {
        type: "doughnut",
        data: data,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: "bottom",
                    labels: { padding: 15, font: { size: 13 } }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const value = context.parsed;
                            const percentage = total > 0 ? ((value / total) * 100).toFixed(1) : 0;
                            return `${context.label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

function renderTypeChart(stats) {
    const ctx = document.getElementById("typeChart");
    if (!ctx) return;

    const data = {
        labels: ["Feature", "Bug", "Enhancement"],
        datasets: [{
            label: "Count",
            data: [
                stats.by_type.Feature || 0,
                stats.by_type.Bug || 0,
                stats.by_type.Enhancement || 0
            ],
            backgroundColor: ["#3b82f6", "#dc2626", "#16a34a"],
            borderRadius: 8,
            borderSkipped: false
        }]
    };

    if (typeChartInstance) {
        typeChartInstance.data = data;
        typeChartInstance.update();
        return;
    }

    typeChartInstance = new Chart(ctx, {
        type: "bar",
        data: data,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { stepSize: 1, precision: 0 },
                    grid: { color: "#f1f5f9" }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

const originalLoadStats = loadStats;
loadStats = async function() {
    try {
        const res = await fetch(`${API_BASE}/stats`);
        const data = await res.json();

        if (data.success && data.stats) {
            statTotal.textContent = data.stats.total || 0;
            statP0.textContent = data.stats.by_priority.P0 || 0;
            statP1.textContent = data.stats.by_priority.P1 || 0;
            statP2.textContent = data.stats.by_priority.P2 || 0;

            renderPriorityChart(data.stats);
            renderTypeChart(data.stats);
        }
    } catch (error) {
        console.error("Failed to load stats:", error);
    }
};

loadStats();
