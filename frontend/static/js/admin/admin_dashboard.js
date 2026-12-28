let allServices = [];

document.addEventListener("DOMContentLoaded", () => {

    if (document.getElementById("service-table")) {
        wireServiceFilters();
        loadServices();
    }

    if (document.getElementById("admin-map")) {
        loadDangerZones();
    }
});

function wireServiceFilters() {
    const searchInput = document.getElementById("service-search");
    const statusSelect = document.getElementById("service-status-filter");

    if (searchInput) {
        searchInput.addEventListener("input", applyServiceFilters);
    }
    if (statusSelect) {
        statusSelect.addEventListener("change", applyServiceFilters);
    }
}

/* =========================
   SERVICES REVIEW (SAFE & FINAL)
========================= */
async function loadServices() {

    const mode = window.SERVICE_MODE || "all";

    const url =
        mode === "approved_only"
            ? "/admin/api/services/approved"
            : "/admin/api/services";

    try {
        const res = await fetch(url);
        allServices = await res.json();
        applyServiceFilters();
    } catch (err) {
        console.error("Failed to load services:", err);
    }
}

function applyServiceFilters() {
    const table = document.getElementById("service-table");
    if (!table) return;

    const mode = window.SERVICE_MODE || "all";
    const searchInput = document.getElementById("service-search");
    const statusSelect = document.getElementById("service-status-filter");

    const query = (searchInput?.value || "").trim().toLowerCase();
    const statusFilter = (statusSelect?.value || "ALL").toUpperCase();

    const filtered = allServices.filter(s => {
        const name = (s.name || "").toLowerCase();
        const type = (s.type || "").toLowerCase();

        const matchesQuery = !query || name.includes(query) || type.includes(query);

        let matchesStatus = true;
        if (statusFilter !== "ALL") {
            const approved = Number(s.approved);
            if (statusFilter === "PENDING") matchesStatus = approved === 0;
            if (statusFilter === "APPROVED") matchesStatus = approved === 1;
            if (statusFilter === "REJECTED") matchesStatus = approved === 2;
        }

        return matchesQuery && matchesStatus;
    });

    renderServices(table, filtered, mode);
}

function renderServices(table, services, mode) {
    table.innerHTML = "";

    services.forEach(s => {

        // -------------------------
        // STATUS HANDLING (FIXED)
        // -------------------------
        let statusText = "Pending";
        let statusClass = "pending";

        if (s.approved === 1) {
            statusText = "Approved";
            statusClass = "approved";
        }

        if (s.approved === 2) {
            statusText = "Rejected";
            statusClass = "rejected";
        }

        const row = document.createElement("tr");

        row.innerHTML = `
            <td><strong>${s.name}</strong></td>
            <td>${s.type || "â€”"}</td>
            <td>
                <span class="badge ${statusClass}">
                    ${statusText}
                </span>
            </td>
            <td>
                ${renderServiceActions(s, mode)}
            </td>
        `;

        table.appendChild(row);
    });
}

/* =========================
   ACTION RENDERER (SAFE)
========================= */
function renderServiceActions(service, mode) {

    // -------------------------
    // APPROVED-ONLY PAGE
    // -------------------------
    if (mode === "approved_only") {
        return `
            <button class="btn-sm btn-danger"
                onclick="deleteService(${service.id})">
                Delete
            </button>
        `;
    }

    // -------------------------
    // APPROVED
    // -------------------------
    if (service.approved === 1) {
        return `
            <button class="btn-sm btn-danger"
                onclick="deleteService(${service.id})">
                Delete
            </button>
        `;
    }

    // -------------------------
    // REJECTED
    // -------------------------
    if (service.approved === 2) {
        return `
            <button class="btn-sm btn-danger"
                onclick="deleteService(${service.id})">
                Delete
            </button>
        `;
    }

    // -------------------------
    // PENDING (0)
    // -------------------------
    return `
        <div class="action-btn-group">
            <button class="btn-sm btn-approve"
                onclick="approveService(${service.id})">
                Approve
            </button>

            <button class="btn-sm btn-reject"
                onclick="rejectService(${service.id})">
                Reject
            </button>

            <button class="btn-sm btn-danger"
                onclick="deleteService(${service.id})">
                Delete
            </button>
        </div>
    `;
}

/* =========================
   SERVICE ACTIONS
========================= */
async function approveService(serviceId) {
    try {
        await fetch(`/admin/api/approve-service/${serviceId}`, {
            method: "POST"
        });
        loadServices();
    } catch (err) {
        console.error("Approve service failed:", err);
    }
}

async function rejectService(serviceId) {

    const ok = confirm(
        "Reject this service?\n\nIt will not be visible to tourists."
    );
    if (!ok) return;

    try {
        await fetch(`/admin/api/reject-service/${serviceId}`, {
            method: "POST"
        });
        loadServices();
    } catch (err) {
        console.error("Reject service failed:", err);
    }
}

async function deleteService(serviceId) {

    const confirmDelete = confirm(
        "âš ï¸ This will permanently delete the service and all related data.\n\nAre you sure?"
    );

    if (!confirmDelete) return;

    try {
        await fetch(`/admin/api/delete-service/${serviceId}`, {
            method: "DELETE"
        });
        loadServices();
    } catch (err) {
        console.error("Delete service failed:", err);
    }
}

/* =========================
   DANGER ZONE REVIEW (UNCHANGED)
========================= */
async function loadDangerZones() {

    const map = L.map("admin-map").setView([18.5204, 73.8567], 13);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors"
    }).addTo(map);

    const list = document.getElementById("zone-list");
    if (list) list.innerHTML = "";

    try {
        const res = await fetch("/admin/api/zones");
        const zones = await res.json();

        zones.forEach(z => {

            L.circle([z.lat, z.lng], {
                radius: z.radius,
                color: "red",
                fillOpacity: 0.3
            })
            .addTo(map)
            .bindPopup(`âš ï¸ ${formatRisk(z.risk)}`);

            if (list) {
                const li = document.createElement("li");
                li.innerHTML = `
                    <strong>${formatRisk(z.risk)}</strong> (${z.radius}m)
                    <br>
                    <button class="btn-sm btn-approve"
                        onclick="approveZone(${z.id})">
                        Approve
                    </button>
                `;
                list.appendChild(li);
            }
        });

    } catch (err) {
        console.error("Failed to load zones:", err);
    }
}

async function approveZone(zoneId) {
    try {
        await fetch(`/admin/api/approve-zone/${zoneId}`, {
            method: "POST"
        });
        loadDangerZones();
    } catch (err) {
        console.error("Approve zone failed:", err);
    }
}

/* =========================
   HELPERS
========================= */
function formatRisk(risk) {
    return risk
        .replace(/_/g, " ")
        .toLowerCase()
        .replace(/\b\w/g, c => c.toUpperCase());
}
