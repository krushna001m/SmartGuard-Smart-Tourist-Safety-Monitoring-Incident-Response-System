let map;
let zoneModeActive = false;

/* =========================
   ZONE STATE
========================= */
let zoneCircles = {};          // zoneId -> Leaflet circle
let selectedZoneId = null;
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

    initZoneMap();
    bindZoneControls();
    loadExistingZones(serviceId);

    document.getElementById("add-zone-btn")
        .addEventListener("click", toggleZoneMode);

    document.getElementById("save-zone-btn")
        .addEventListener("click", saveDangerZone);
});

// =========================
// MAP INITIALIZATION
// =========================
function initZoneMap() {
    map = L.map("zone-map").setView([18.5204, 73.8567], 13);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors"
    }).addTo(map);

    map.on("click", onMapClick);
}

// =========================
// CONTROL BINDINGS
// =========================
function bindZoneControls() {
    document.getElementById("search-btn")?.addEventListener("click", searchLocation);
    document.getElementById("goto-area-btn")?.addEventListener("click", goToMyArea);
    document.getElementById("set-location-btn")?.addEventListener("click", setCurrentLocation);
}

// =========================
// TOGGLE ZONE MODE
// =========================
function toggleZoneMode() {

    const addBtn = document.getElementById("add-zone-btn");
    const saveBtn = document.getElementById("save-zone-btn");

    zoneModeActive = !zoneModeActive;

    if (zoneModeActive) {
        addBtn.innerText = "✖ Cancel";
        saveBtn.disabled = true;
        pendingLatLng = null;

        if (!previewMarker) {
            previewMarker = L.marker(map.getCenter()).addTo(map);
        }

    } else {
        addBtn.innerText = "➕ Set Danger Zone";
        saveBtn.disabled = true;
        cleanupPreview();
    }
}

// =========================
// MAP CLICK HANDLER (PREVIEW ONLY)
// =========================
function onMapClick(e) {

    if (!zoneModeActive) return;

    pendingLatLng = e.latlng;

    if (!previewMarker) {
        previewMarker = L.marker(e.latlng).addTo(map);
    } else {
        previewMarker.setLatLng(e.latlng);
    }

    document.getElementById("save-zone-btn").disabled = false;
}

// =========================
// SAVE DANGER ZONE (EXPLICIT)
// =========================
async function saveDangerZone() {

    if (!pendingLatLng) {
        alert("Please select a location on the map");
        return;
    }

    const serviceId = localStorage.getItem("service_id");
    const riskType = document.getElementById("risk-type").value;
    const radius = parseInt(document.getElementById("risk-radius").value);
    
    // Get the until date/time
    const untilInput = document.getElementById("until-datetime").value;
    let untilDate = null;
    
    if (untilInput) {
        // The datetime-local input gives us a string like "2026-02-04T19:14:00"
        // This represents LOCAL time (not UTC)
        
        // Parse the string directly
        const parts = untilInput.split('T');
        const [year, month, day] = parts[0].split('-').map(Number);
        const [hours, minutes, seconds] = parts[1].split(':').map(Number);
        
        // Create a UTC date assuming the input values are in UTC (temporary)
        const utcDate = new Date(Date.UTC(year, month - 1, day, hours, minutes, seconds || 0));
        
        // Get the timezone offset in MINUTES
        // For IST (UTC+5:30): getTimezoneOffset() returns -330 (negative = ahead of UTC)
        // getTimezoneOffset() = "minutes behind UTC" (positive for behind, negative for ahead)
        const tzOffsetMinutes = new Date(year, month - 1, day, hours, minutes).getTimezoneOffset();
        
        // Convert from LOCAL time to UTC:
        // The input represents local time. We created utcDate treating input as UTC.
        // To correct this, we ADD the offset (which is negative for IST)
        // Local 7:14 PM IST → 1:44 PM UTC requires subtracting 5:30 hours
        // getTimezoneOffset() for IST = -330, so: -330 * 60 * 1000 = subtract 5:30 hours ✓
        const correctedUtcTime = utcDate.getTime() + (tzOffsetMinutes * 60 * 1000);
        const finalDate = new Date(correctedUtcTime);
        
        untilDate = finalDate.toISOString();
        
        console.log(`Local input: ${untilInput}`);
        console.log(`TZ offset: ${tzOffsetMinutes} min (${tzOffsetMinutes/60} hours)`);
        console.log(`Input treated as UTC: ${utcDate}`);
        console.log(`Corrected to actual UTC: ${finalDate}`);
        console.log(`ISO (sent to backend): ${untilDate}`);
    }

    const payload = {
        service_id: serviceId,
        lat: pendingLatLng.lat,
        lng: pendingLatLng.lng,
        radius,
        riskType,
        until: untilDate,
        visibility: true
    };

    try {
        const res = await fetch("/service/api/report-zone", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await res.json();
        if (!res.ok || data.status !== "submitted") {
            throw new Error(data.error || "Failed to save");
        }

        const zone = data.zone;

        drawZone(zone);
        addZoneToList(zone);

        cleanupPreview();
        toggleZoneMode();
        
        // Reset form fields
        document.getElementById("until-datetime").value = "";
        
        // Reset visibility toggle if it exists
        const visibilityToggle = document.getElementById("visibility-toggle");
        if (visibilityToggle) {
            visibilityToggle.checked = true;
        }

        alert("✅ Danger zone saved");

    } catch (err) {
        console.error(err);
        alert("❌ Failed to save danger zone: " + err.message);
    }
}

// =========================
// LOAD EXISTING ZONES
// =========================
async function loadExistingZones(serviceId) {
    try {
        const res = await fetch(`/service/api/zones/${serviceId}`);
        if (!res.ok) return;

        const zones = await res.json();
        document.getElementById("zone-list").innerHTML = "";

        zones.forEach(zone => {
            drawZone(zone);
            addZoneToList(zone);
        });

    } catch (err) {
        console.error("Failed to load zones", err);
    }
}

// =========================
// DRAW ZONE
// =========================
function drawZone(zone) {

    const circle = L.circle([zone.lat, zone.lng], {
        radius: zone.radius,
        color: zone.status === "APPROVED" ? "green" : "red",
        fillOpacity: 0.3
    }).addTo(map);

    circle.bindPopup(
        `⚠️ ${formatRisk(zone.risk_type)}<br>Status: ${zone.status}`
    );

    circle.on("click", () => selectZone(zone.id));
    zoneCircles[zone.id] = circle;
}

// =========================
// SELECT ZONE
// =========================
function selectZone(zoneId) {

    selectedZoneId = zoneId;

    Object.values(zoneCircles).forEach(c =>
        c.setStyle({ weight: 1 })
    );

    const circle = zoneCircles[zoneId];
    circle.setStyle({ weight: 4 });

    const center = circle.getLatLng();

    if (!previewMarker) {
        previewMarker = L.marker(center).addTo(map);
    } else {
        previewMarker.setLatLng(center);
    }

    map.panTo(center);
}

// =========================
// DELETE ZONE
// =========================
async function deleteZone(zoneId) {

    if (!confirm("Delete this danger zone?")) return;

    const serviceId = localStorage.getItem("service_id");

    try {
        const res = await fetch(
            `/service/api/zone/${zoneId}?service_id=${serviceId}`,
            { method: "DELETE" }
        );

        const data = await res.json();
        if (!res.ok || data.status !== "deleted") {
            throw new Error();
        }

        map.removeLayer(zoneCircles[zoneId]);
        delete zoneCircles[zoneId];
        document.getElementById(`zone-${zoneId}`).remove();

        alert("✅ Danger zone deleted");

    } catch {
        alert("❌ Failed to delete zone");
    }
}

// =========================
// EDIT ZONE
// =========================
async function editZone(zoneId) {

    const newRisk = prompt("Enter new risk type");
    const newRadius = prompt("Enter new radius (meters)");
    const newUntil = prompt("Enter expiry date/time (ISO format, e.g., 2026-02-15T18:00:00Z) or leave blank for permanent");

    if (!newRisk || !newRadius) return;

    const serviceId = localStorage.getItem("service_id");
    let untilDate = null;
    
    if (newUntil && newUntil.trim() !== "") {
        try {
            untilDate = new Date(newUntil).toISOString();
        } catch {
            alert("Invalid date format");
            return;
        }
    }

    try {
        const res = await fetch(`/service/api/zone/${zoneId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                service_id: serviceId,
                riskType: newRisk,
                radius: parseInt(newRadius),
                until: untilDate,
                visibility: true
            })
        });

        const data = await res.json();
        if (!res.ok || data.status !== "updated") {
            throw new Error(data.error || "Update failed");
        }

        map.removeLayer(zoneCircles[zoneId]);
        drawZone(data.zone);
        document.getElementById(`zone-${zoneId}`).remove();
        addZoneToList(data.zone);

        alert("✅ Danger zone updated");

    } catch (err) {
        alert("❌ Failed to update zone: " + err.message);
    }
}

// =========================
// ZONE LIST UI
// =========================
function addZoneToList(zone) {

    const li = document.createElement("li");
    li.id = `zone-${zone.id}`;

    // Format the until date if it exists - display in local timezone
    let untilText = "Permanent";
    if (zone.until) {
        const untilDate = new Date(zone.until);
        // Format as local time string (YYYY-MM-DD HH:MM:SS)
        untilText = untilDate.toLocaleString();
    }

    // Show actual visibility status (considering both time and manual toggle)
    const actuallyVisible = zone.is_visible ? "✅ Visible" : "❌ Hidden";
    const isExpired = zone.until && !zone.is_visible && zone.visibility ? " (Expired)" : "";

    li.innerHTML = `
        <strong>${formatRisk(zone.risk_type)}</strong><br>
        Radius: ${zone.radius}m<br>
        Status: ${zone.status}<br>
        Until: ${untilText}${isExpired}<br>
        Current Status: ${actuallyVisible}<br>
        <button onclick="editZone(${zone.id})">✏️ Edit</button>
        <button onclick="deleteZone(${zone.id})">🗑 Delete</button>
    `;

    document.getElementById("zone-list").appendChild(li);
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
function formatRisk(risk) {
    return risk
        .replace(/_/g, " ")
        .toLowerCase()
        .replace(/\b\w/g, c => c.toUpperCase());
}
