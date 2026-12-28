document.addEventListener("DOMContentLoaded", () => {

    // =========================
    // AUTH GUARD (REAL)
    // =========================
    const serviceId = localStorage.getItem("service_id");
    if (!serviceId) {
        alert("Please login as service provider");
        window.location.href = "/service/login";
        return;
    }

    loadServiceStatus(serviceId);
    loadPreviewMap(serviceId);
});
document.addEventListener("DOMContentLoaded", () => {
    fetch("/service/api/me")
        .then(res => res.json())
        .then(service => {
            if (service.service_category !== "EMERGENCY") {
                const alertsTab = document.getElementById("alerts-tab");
                if (alertsTab) {
                    alertsTab.style.display = "none";
                }
            }
        })
        .catch(err => console.error("Service info error:", err));
});

// =========================
// LOAD SERVICE STATUS
// =========================
async function loadServiceStatus(serviceId) {
    try {
        // ✅ FIXED URL
        const res = await fetch(`/admin/api/services`);
        const services = await res.json();

        const service = services.find(s => s.id == serviceId);
        if (!service) return;

        const badge = document.getElementById("approval-status");
        if (!badge) return;

        badge.innerText = service.approved ? "APPROVED" : "PENDING";
        badge.className = "status-indicator " + (service.approved ? "safe" : "pending");

        // Load and display location
        try {
            const locationRes = await fetch(`/service/api/location/${serviceId}`);
            if (locationRes.ok) {
                const locationData = await locationRes.json();
                const longitudeEl = document.getElementById("service-longitude");
                const latitudeEl = document.getElementById("service-latitude");
                
                if (longitudeEl && latitudeEl) {
                    longitudeEl.innerText = locationData.longitude.toFixed(6);
                    latitudeEl.innerText = locationData.latitude.toFixed(6);
                }
            }
        } catch (locationErr) {
            console.warn("Location data not available:", locationErr);
        }

    } catch (err) {
        console.error("Status load failed:", err);
    }
}

// =========================
// MAP PREVIEW
// =========================
async function loadPreviewMap(serviceId) {

    const container = document.getElementById("preview-map");
    if (!container) return;

    let lat = 18.5204;
    let lng = 73.8567;

    try {
        const res = await fetch(`/service/api/location/${serviceId}`);
        if (res.ok) {
            const data = await res.json();
            lat = data.latitude;
            lng = data.longitude;
        }
    } catch (err) {
        console.warn("Using default map preview");
    }

    // 🔹 CREATE MAP
    const map = L.map("preview-map").setView([lat, lng], 13);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors"
    }).addTo(map);

    L.marker([lat, lng])
        .addTo(map)
        .bindPopup("📍 Your Service Location")
        .openPopup();

    // =========================
    // 🔥 CRITICAL FIX FOR HALF MAP
    // =========================
    setTimeout(() => {
        map.invalidateSize();
    }, 200);
}
