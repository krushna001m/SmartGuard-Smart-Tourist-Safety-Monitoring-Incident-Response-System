let map;
let spotModeActive = false;

/* =========================
   SPOT STATE
========================= */
let spotMarkers = {};          // spotId -> Leaflet marker
let selectedSpotId = null;
let previewMarker = null;      // marker before saving
let pendingLatLng = null;      // selected coords before save

document.addEventListener("DOMContentLoaded", () => {

    // =========================
    // AUTH GUARD
    // =========================
    const serviceId = localStorage.getItem("service_id");
    if (!serviceId) {
        alert("Please login as service provider");
        window.location.href = "/service/login";
        return;
    }

    initSpotMap();
    bindSpotControls();
    loadExistingSpots(serviceId);

    document.getElementById("add-spot-btn")
        .addEventListener("click", toggleSpotMode);

    document.getElementById("save-spot-btn")
        .addEventListener("click", saveTouristSpot);
});

// =========================
// MAP INITIALIZATION
// =========================
function initSpotMap() {
    map = L.map("spot-map").setView([18.5204, 73.8567], 13);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors"
    }).addTo(map);

    map.on("click", onMapClick);
}

// =========================
// CONTROL BINDINGS
// =========================
function bindSpotControls() {
    document.getElementById("search-btn")?.addEventListener("click", searchLocation);
    document.getElementById("goto-area-btn")?.addEventListener("click", goToMyArea);
    document.getElementById("set-location-btn")?.addEventListener("click", setCurrentLocation);
    
    // Show spot type icon preview when type changes
    document.getElementById("spot-type")?.addEventListener("change", updateSpotTypePreview);
}

// =========================
// TOGGLE SPOT MODE
// =========================
function toggleSpotMode() {

    const addBtn = document.getElementById("add-spot-btn");
    const saveBtn = document.getElementById("save-spot-btn");

    spotModeActive = !spotModeActive;

    if (spotModeActive) {
        addBtn.innerText = "✖ Cancel";
        saveBtn.disabled = true;
        pendingLatLng = null;

        if (!previewMarker) {
            previewMarker = L.marker(map.getCenter()).addTo(map);
        }

    } else {
        addBtn.innerText = "➕ Set Tourist Spot";
        saveBtn.disabled = true;
        cleanupPreview();
    }
}

// =========================
// MAP CLICK HANDLER (PREVIEW ONLY)
// =========================
function onMapClick(e) {

    if (!spotModeActive) return;

    pendingLatLng = e.latlng;

    if (!previewMarker) {
        previewMarker = L.marker(e.latlng).addTo(map);
    } else {
        previewMarker.setLatLng(e.latlng);
    }

    document.getElementById("save-spot-btn").disabled = false;
}

// =========================
// SAVE TOURIST SPOT (EXPLICIT)
// =========================
async function saveTouristSpot() {

    if (!pendingLatLng) {
        alert("Please select a location on the map");
        return;
    }

    const name = document.getElementById("spot-name").value.trim();
    if (!name) {
        alert("Please enter the spot name");
        return;
    }

    const serviceId = localStorage.getItem("service_id");
    const description = document.getElementById("spot-description").value.trim();
    const spotType = document.getElementById("spot-type").value;

    const payload = {
        service_id: serviceId,
        name,
        description,
        lat: pendingLatLng.lat,
        lng: pendingLatLng.lng,
        spotType
    };

    try {
        const res = await fetch("/service/api/report-spot", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await res.json();
        if (!res.ok || data.status !== "submitted") {
            throw new Error();
        }

        const spot = data.spot;

        drawSpot(spot);
        addSpotToList(spot);

        // Clear form
        document.getElementById("spot-name").value = "";
        document.getElementById("spot-description").value = "";
        document.getElementById("spot-type").value = "LANDMARK";
        updateSpotTypePreview();

        cleanupPreview();
        toggleSpotMode();

        alert("✅ Tourist spot saved");

    } catch (err) {
        console.error(err);
        alert("❌ Failed to save tourist spot");
    }
}

// =========================
// LOAD EXISTING SPOTS
// =========================
async function loadExistingSpots(serviceId) {
    try {
        const res = await fetch(`/service/api/spots/${serviceId}`);
        if (!res.ok) return;

        const spots = await res.json();
        document.getElementById("spot-list").innerHTML = "";

        spots.forEach(spot => {
            drawSpot(spot);
            addSpotToList(spot);
        });

    } catch (err) {
        console.error("Failed to load spots", err);
    }
}

// =========================
// DRAW SPOT
// =========================
function drawSpot(spot) {

    const marker = L.marker([spot.lat, spot.lng], {
        icon: getSpotIcon(spot.spot_type, spot.status)
    })
    .bindPopup(
        `<strong>⭐ ${spot.name}</strong><br>${formatSpotType(spot.spot_type)}<br>Status: ${spot.status}`
    )
    .addTo(map);

    marker.on("click", () => selectSpot(spot.id));
    spotMarkers[spot.id] = marker;
}

// =========================
// SELECT SPOT
// =========================
function selectSpot(spotId) {

    selectedSpotId = spotId;
    const marker = spotMarkers[spotId];
    
    if (marker) {
        marker.openPopup();
        map.panTo(marker.getLatLng());
    }
}

// =========================
// DELETE SPOT
// =========================
async function deleteSpot(spotId) {

    if (!confirm("Delete this tourist spot?")) return;

    const serviceId = localStorage.getItem("service_id");

    try {
        const res = await fetch(
            `/service/api/spot/${spotId}?service_id=${serviceId}`,
            { method: "DELETE" }
        );

        const data = await res.json();
        if (!res.ok || data.status !== "deleted") {
            throw new Error();
        }

        map.removeLayer(spotMarkers[spotId]);
        delete spotMarkers[spotId];
        document.getElementById(`spot-${spotId}`).remove();

        alert("✅ Tourist spot deleted");

    } catch {
        alert("❌ Failed to delete spot");
    }
}

// =========================
// EDIT SPOT
// =========================
async function editSpot(spotId) {

    const newName = prompt("Enter new spot name");
    const newDesc = prompt("Enter new description");
    const newType = prompt("Enter spot type (LANDMARK, MUSEUM, PARK, etc.)");

    if (!newName || !newType) return;

    const serviceId = localStorage.getItem("service_id");

    try {
        const res = await fetch(`/service/api/spot/${spotId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                service_id: serviceId,
                name: newName,
                description: newDesc,
                spotType: newType
            })
        });

        const data = await res.json();
        if (!res.ok || data.status !== "updated") {
            throw new Error();
        }

        map.removeLayer(spotMarkers[spotId]);
        drawSpot(data.spot);
        document.getElementById(`spot-${spotId}`).remove();
        addSpotToList(data.spot);

        alert("✅ Tourist spot updated");

    } catch {
        alert("❌ Failed to update spot");
    }
}

// =========================
// SPOT LIST UI
// =========================
function addSpotToList(spot) {

    const li = document.createElement("li");
    li.id = `spot-${spot.id}`;

    li.innerHTML = `
        <strong>⭐ ${spot.name}</strong><br>
        Type: ${formatSpotType(spot.spot_type)}<br>
        Status: ${spot.status}<br>
        <button onclick="editSpot(${spot.id})">✏️ Edit</button>
        <button onclick="deleteSpot(${spot.id})">🗑 Delete</button>
    `;

    document.getElementById("spot-list").appendChild(li);
}

// =========================
// CLEANUP
// =========================
function cleanupPreview() {
    if (previewMarker) {
        map.removeLayer(previewMarker);
        previewMarker = null;
    }
    pendingLatLng = null;
}

// =========================
// LOCATION HELPERS
// =========================
function goToMyArea() {
    navigator.geolocation?.getCurrentPosition(
        pos => map.setView([pos.coords.latitude, pos.coords.longitude], 14)
    );
}

function setCurrentLocation() {
    navigator.geolocation?.getCurrentPosition(
        pos => map.setView([pos.coords.latitude, pos.coords.longitude], 15)
    );
}

async function searchLocation() {
    const q = document.getElementById("location-search").value;
    if (!q) return;

    const res = await fetch(
        `https://nominatim.openstreetmap.org/search?format=json&q=${q}`
    );
    const data = await res.json();
    if (data.length) {
        map.setView([data[0].lat, data[0].lon], 15);
    }
}

// =========================
// FORMAT
// =========================
function formatSpotType(type) {
    return type
        .replace(/_/g, " ")
        .toLowerCase()
        .replace(/\b\w/g, c => c.toUpperCase());
}

// =========================
// UPDATE SPOT TYPE PREVIEW
// =========================
function updateSpotTypePreview() {
    const spotType = document.getElementById("spot-type").value;
    const preview = document.getElementById("spot-type-preview");
    const iconDisplay = document.getElementById("spot-icon-display");
    const typeLabel = document.getElementById("spot-type-label");
    
    const cfg = SPOT_ICON_CONFIG[spotType] || {
        icon: "fa-star",
        color: "#7f8c8d"
    };
    
    // Build the icon HTML
    iconDisplay.innerHTML = `
        <i class="fa-solid ${cfg.icon}" style="color: ${cfg.color};"></i>
    `;
    
    typeLabel.textContent = formatSpotType(spotType);
    preview.style.display = "block";
}

// =========================
// SPOT ICON CONFIG (EMOJI BASED)
// =========================
const SPOT_ICON_CONFIG = {
    "LANDMARK": { emoji: "🏛️" },
    "MUSEUM": { emoji: "🏛️" },
    "PARK": { emoji: "🌳" },
    "TEMPLE": { emoji: "🕉️" },
    "BEACH": { emoji: "🏖️" },
    "RESTAURANT": { emoji: "🍽️" },
    "HOTEL": { emoji: "🏨" },
    "SHOPPING": { emoji: "🛍️" },
    "ENTERTAINMENT": { emoji: "🎭" },
    "OTHER": { emoji: "📍" }
};

function getSpotIcon(spotType, status) {
    const cfg = SPOT_ICON_CONFIG[spotType] || {
        emoji: "📍"
    };

    return L.divIcon({
        className: "spot-marker",
        html: `
            <div style="
                font-size: 32px;
                text-shadow: 0 2px 4px rgba(0,0,0,0.3);
                filter: ${status === "APPROVED" ? "drop-shadow(0 0 2px #27ae60)" : "drop-shadow(0 0 2px #f39c12)"};
            ">
                ${cfg.emoji}
            </div>
        `,
        iconSize: [32, 32],
        iconAnchor: [16, 16],
        popupAnchor: [0, -16]
    });
}

