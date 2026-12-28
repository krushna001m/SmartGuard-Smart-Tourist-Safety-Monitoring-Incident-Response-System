console.log("🚨 tourist_sos.js loaded");

let sosLocked = false; // 🔒 prevent spamming

function sendSOS() {

    if (sosLocked) {
        alert("⚠️ SOS already sent.");
        return;
    }

    // Get selected emergency type from dropdown
    const emergencyType = document.getElementById("emergency-type-dropdown").value;
    
    if (!emergencyType) {
        alert("⚠️ Please select an emergency service type first");
        return;
    }

    sosLocked = true; // 🔒 lock after first send

    const last = window.TouristLocation && typeof TouristLocation.getLastLocation === "function"
        ? TouristLocation.getLastLocation()
        : null;

    if (last && typeof last.lat === "number" && typeof last.lng === "number") {
        sendSOSWithLocation(last.lat, last.lng, emergencyType);
        return;
    }

    if (!navigator.geolocation) {
        alert("Geolocation not supported");
        sosLocked = false;
        return;
    }

    navigator.geolocation.getCurrentPosition(
        pos => {
            sendSOSWithLocation(
                pos.coords.latitude,
                pos.coords.longitude,
                emergencyType
            );
        },
        err => {
            console.error("SOS location error:", err);
            alert("❌ Unable to fetch location");
            sosLocked = false;
        },
        {
            enableHighAccuracy: false,
            timeout: 8000,
            maximumAge: 0
        }
    );
}

function sendSOSWithLocation(lat, lng, emergencyType) {
    const payload = {
        lat: lat,
        lng: lng,
        emergency_type: emergencyType
    };

    fetch('/emergency/sos', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    })
    .then(r => r.json())
    .then(data => {
        console.log("🚨 SOS sent:", data);
        alert(`🚨 SOS sent to ${emergencyType} services.\nHelp is on the way.`);
        // Reset dropdown after successful SOS
        document.getElementById("emergency-type-dropdown").value = "";
    })
    .catch(err => {
        console.error("SOS failed:", err);
        alert("❌ Failed to send SOS");
        sosLocked = false;
    });
}

function setupSOS() {
    const btn = document.getElementById("sos-btn");
    if (!btn) {
        console.warn("⚠️ SOS button not found");
        return;
    }
    btn.addEventListener("click", sendSOS);
}

window.TouristSOS = {
    init: setupSOS
};
