document.addEventListener("DOMContentLoaded", () => {
    fetch("/admin/api/alerts")
        .then(res => res.json())
        .then(alerts => {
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
                } 
                else if (status === "ACKNOWLEDGED") {
                    actionButtons = `
                        <button onclick="updateStatus(${a.id}, 'RESOLVED')">
                            Resolve
                        </button>
                    `;
                }

                const row = `
                    <tr>
                        <td>${a.id}</td>
                        <td>${a.name}</td>
                        <td>${a.mobile}</td>
                        <td>${a.emergency_contact}</td>
                        <td><strong style="color:red">${a.emergency_type}</strong></td>
                        <td>${a.lat.toFixed(4)}, ${a.lng.toFixed(4)}</td>
                        <td>${a.time}</td>
                        <td>${status}</td>
                        <td>${actionButtons}</td>
                    </tr>
                `;

                tbody.innerHTML += row;
            });
        })
        .catch(err => {
            console.error("Failed to load alerts:", err);
        });
});

// =========================
// UPDATE STATUS
// =========================
function updateStatus(alertId, newStatus) {
    fetch(`/admin/api/alerts/${alertId}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: newStatus })
    })
    .then(res => res.json())
    .then(() => {
        location.reload(); // refresh table
    })
    .catch(err => console.error("Status update failed:", err));
}
