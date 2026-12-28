let map;
let serviceMarker = null;
let selectedLat = null;
let selectedLng = null;

document.addEventListener("DOMContentLoaded", async () => {

    // =========================
    // AUTH GUARD
    // =========================
    const serviceId = localStorage.getItem("service_id");
    if (!serviceId) {
        alert("Please login as service provider");
        window.location.href = "/service/login";
        return;
    }

    initServiceMap();

    // Load existing location if already saved
    await loadExistingLocation(serviceId);

    // UI bindings
    bindMapControls();
});

// =========================
// MAP INITIALIZATION
// =========================
function initServiceMap() {

    // Pune default
    const defaultLat = 18.5204;
    const defaultLng = 73.8567;

    map = L.map("service-map").setView([defaultLat, defaultLng], 13);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors"
    }).addTo(map);

    map.on("click", onMapClick);
}

// =========================
// UI CONTROL BINDINGS
// =========================
function bindMapControls() {

    // 🔍 Search location
    document.getElementById("search-btn")?.addEventListener("click", searchLocation);

    // 🧭 Go to My Area (center only)
    document.getElementById("goto-area-btn")?.addEventListener("click", goToMyArea);

    // 📍 Set Current Location (place marker)
    document.getElementById("set-location-btn")?.addEventListener("click", setCurrentLocation);
}

// =========================
// LOAD EXISTING LOCATION
// =========================
async function loadExistingLocation(serviceId) {
    try {
        const res = await fetch(`/service/api/location/${serviceId}`);
        if (!res.ok) return;

        const data = await res.json();
        placeMarker(data.latitude, data.longitude);
        updateLocationValues(data.latitude, data.longitude);

    } catch (err) {
        console.warn("No existing service location found");
    }
}

// =========================
// MAP CLICK HANDLER
// =========================
function onMapClick(e) {
    placeMarker(e.latlng.lat, e.latlng.lng);
    updateLocationValues(e.latlng.lat, e.latlng.lng);
}

// =========================
// PLACE / MOVE MARKER
// =========================
function placeMarker(lat, lng) {

    selectedLat = lat;
    selectedLng = lng;

    if (serviceMarker) {
        map.removeLayer(serviceMarker);
    }

    serviceMarker = L.marker([lat, lng], { draggable: true }).addTo(map);
    serviceMarker.bindPopup("📍 Selected Service Location").openPopup();

    serviceMarker.on("dragend", () => {
        const pos = serviceMarker.getLatLng();
        updateLocationValues(pos.lat, pos.lng);
    });

    map.panTo([lat, lng]);
}

// =========================
// UPDATE UI VALUES
// =========================
function updateLocationValues(lat, lng) {
    selectedLat = lat;
    selectedLng = lng;

    document.getElementById("lat-value").innerText = lat.toFixed(6);
    document.getElementById("lng-value").innerText = lng.toFixed(6);

    document.getElementById("save-location-btn").disabled = false;
}

// =========================
// 🧭 GO TO MY AREA (NO MARKER)
// =========================
function goToMyArea() {
    if (!navigator.geolocation) {
        alert("Geolocation not supported");
        return;
    }

    navigator.geolocation.getCurrentPosition(
        pos => {
            const lat = pos.coords.latitude;
            const lng = pos.coords.longitude;
            map.setView([lat, lng], 14);
        },
        () => alert("Unable to fetch current location")
    );
}

// =========================
// 📍 SET CURRENT LOCATION (PLACE MARKER)
// =========================
function setCurrentLocation() {
    if (!navigator.geolocation) {
        alert("Geolocation not supported");
        return;
    }

    navigator.geolocation.getCurrentPosition(
        pos => {
            placeMarker(pos.coords.latitude, pos.coords.longitude);
            updateLocationValues(pos.coords.latitude, pos.coords.longitude);
            map.setView([pos.coords.latitude, pos.coords.longitude], 15);
        },
        () => alert("Unable to fetch current location")
    );
}

// =========================
// 🔍 SEARCH LOCATION
// =========================
async function searchLocation() {
    const query = document.getElementById("location-search").value.trim();
    if (!query) return;

    try {
        const res = await fetch(
            `https://nominatim.openstreetmap.org/search?format=json&q=${query}`
        );
        const data = await res.json();

        if (!data.length) {
            alert("Location not found");
            return;
        }

        const lat = parseFloat(data[0].lat);
        const lng = parseFloat(data[0].lon);

        map.setView([lat, lng], 15);

    } catch (err) {
        console.error("Search error:", err);
        alert("Search failed");
    }
}

// =========================
// SAVE LOCATION
// =========================
document.getElementById("save-location-btn")?.addEventListener("click", async () => {

    if (!selectedLat || !selectedLng) {
        alert("Please select a location on the map.");
        return;
    }

    const serviceId = localStorage.getItem("service_id");

    const payload = {
        service_id: serviceId,
        latitude: selectedLat,
        longitude: selectedLng
    };

    try {
        const res = await fetch("/service/api/location", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (!res.ok || data.status !== "saved") {
            throw new Error("Save failed");
        }

        alert("✅ Service location saved successfully");

    } catch (err) {
        console.error("Save error:", err);
        alert("❌ Failed to save service location");
    }
});
