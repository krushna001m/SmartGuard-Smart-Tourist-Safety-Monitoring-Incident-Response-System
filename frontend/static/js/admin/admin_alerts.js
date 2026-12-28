document.addEventListener("DOMContentLoaded", () => {
    fetch("/admin/api/alerts")
        .then(res => res.json())
        .then(alerts => {
            const box = document.getElementById("alert-list");
            box.innerHTML = "";

            alerts.forEach(a => {
                const div = document.createElement("div");
                div.className = "alert-card";
                div.innerHTML = `
                    <strong>Tourist:</strong> ${a.tourist_id}<br>
                    <strong>Location:</strong> ${a.lat}, ${a.lng}<br>
                    <strong>Time:</strong> ${a.time}<br>
                    <strong>Status:</strong> ${a.status}
                `;
                box.appendChild(div);
            });
        });
});
