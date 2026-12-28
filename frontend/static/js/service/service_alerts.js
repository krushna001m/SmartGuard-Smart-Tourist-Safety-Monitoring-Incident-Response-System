function renderAlerts(alerts) {
    const tbody = document.querySelector("#alerts-table tbody");
    tbody.innerHTML = "";

    alerts.forEach(a => {
        const status = (a.status || "").toUpperCase();
        let actionButtons = "";

        if (status === "NEW") {
            actionButtons = `
                <button onclick="updateStatus(${a.id}, 'ACKNOWLEDGED')">
                    Acknowledge
                </button>
            `;
        } else if (status === "ACKNOWLEDGED") {
            actionButtons = `
                <button onclick="updateStatus(${a.id}, 'RESOLVED')">
                    Resolve
                </button>
            `;
        }

        const lat = Number(a.lat);
        const lng = Number(a.lng);

        const row = `
            <tr>
                <td>${a.id}</td>
                <td>${a.name || "-"}</td>
                <td>${a.mobile || "-"}</td>
                <td>${a.emergency_contact || "-"}</td>
                <td><strong style="color:red">${a.emergency_type || "-"}</strong></td>
                <td>${Number.isFinite(lat) ? lat.toFixed(4) : "-"}, ${Number.isFinite(lng) ? lng.toFixed(4) : "-"}</td>
                <td>${a.time || "-"}</td>
                <td>${status || "-"}</td>
                <td>${actionButtons}</td>
            </tr>
        `;

        tbody.innerHTML += row;
    });
}

function loadAlerts() {
    fetch("/emergency/service/alerts")
        .then(res => res.json())
        .then(renderAlerts)
        .catch(err => {
            console.error("Failed to load service alerts:", err);
        });
}

document.addEventListener("DOMContentLoaded", () => {
    loadAlerts();
    // Poll every 5 seconds for new SOS alerts
    setInterval(loadAlerts, 5000);
});

// =========================
// UPDATE STATUS (SERVICE)
// =========================
function updateStatus(alertId, newStatus) {
    fetch(`/emergency/alerts/${alertId}/status`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: newStatus })
    })
    .then(res => res.json())
    .then(() => {
        location.reload();
    })
    .catch(err => console.error("Status update failed:", err));
}
