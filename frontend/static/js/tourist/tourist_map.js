/**
 * TOURIST_MAP.JS
 * Adapter over existing map_handler logic
 * Keeps original behavior but exposes a clean TouristMap API
 */

console.log("📦 tourist_map.js EXECUTED");

/* =========================
   ORIGINAL MAP STATE
========================= */
let map = null;
let userMarker = null;
let zoneCircle = null;
let hasCenteredOnce = false; // 🔒 prevent aggressive panning

// 🆕 Service markers (separate from user)
let serviceMarkers = [];
let touristSpotMarkers = [];

/* =========================
   🆕 SERVICE ICON CONFIG (ONLINE)
========================= */

const SERVICE_ICON_CONFIG = {
    // Emergency Services (mapped from emergency_type)
    AMBULANCE_108: { icon: "fa-ambulance", color: "#e74c3c" },
    HOSPITAL: { icon: "fa-hospital", color: "#e74c3c" },
    POLICE_112: { icon: "fa-shield-halved", color: "#2c3e50" },
    POLICE: { icon: "fa-shield-halved", color: "#2c3e50" },
    POLICE_DEPT: { icon: "fa-shield-halved", color: "#2c3e50" },
    FIRE_RESCUE: { icon: "fa-fire", color: "#e67e22" },
    TOURIST_POLICE: { icon: "fa-shield", color: "#3498db" },
    TRAFFIC_CTRL: { icon: "fa-person-hiking", color: "#f39c12" },
    DISASTER_AUTH: { icon: "fa-exclamation-triangle", color: "#c0392b" },
    EMBASSY: { icon: "fa-flag", color: "#2980b9" },
    TRANSLATION: { icon: "fa-language", color: "#16a085" },
    MUNICIPAL: { icon: "fa-building", color: "#7f8c8d" },
    CENTRAL_112: { icon: "fa-phone", color: "#c0392b" },
    // Regular Services
    HOTEL: { icon: "fa-hotel", color: "#8e44ad" },
    RESTAURANT: { icon: "fa-utensils", color: "#d35400" },
    MUSEUM: { icon: "fa-landmark", color: "#16a085" },
    EVENT: { icon: "fa-calendar-days", color: "#2980b9" },
    ACTIVITY: { icon: "fa-person-hiking", color: "#27ae60" }
};



function getServiceIcon(type) {
    const cfg = SERVICE_ICON_CONFIG[type] || {
        icon: "fa-location-dot",
        color: "#7f8c8d"
    };

    return L.divIcon({
        className: "service-marker",
        html: `
            <div style="
                background: white;
                border-radius: 50%;
                padding: 6px;
                box-shadow: 0 2px 6px rgba(0,0,0,0.3);
                display: flex;
                align-items: center;
                justify-content: center;
            ">
                <i class="fa-solid ${cfg.icon}" style="
                    color: ${cfg.color};
                    font-size: 18px;
                "></i>
            </div>
        `,
        iconSize: [32, 32],
        iconAnchor: [16, 16],
        popupAnchor: [0, -16]
    });
}
const TOURIST_SPOT_EMOJI = {
    LANDMARK: "🏛️",
    MUSEUM: "🏛️",
    PARK: "🌳",
    TEMPLE: "🕉️",
    BEACH: "🏖️",
    RESTAURANT: "🍽️",
    HOTEL: "🏨",
    SHOPPING: "🛍️",
    ENTERTAINMENT: "🎭",
    OTHER: "📍"
};

function getTouristSpotIcon(spotType) {
    const emoji = TOURIST_SPOT_EMOJI[spotType] || "📍";

    return L.divIcon({
        className: "tourist-spot-marker",
        html: `
            <div style="
                font-size: 30px;
                text-shadow: 0 2px 6px rgba(0,0,0,0.35);
            ">${emoji}</div>
        `,
        iconSize: [30, 30],
        iconAnchor: [15, 15],
        popupAnchor: [0, -15]
    });
}

function clearTouristSpotMarkers() {
    touristSpotMarkers.forEach(marker => {
        if (map && marker) map.removeLayer(marker);
    });
    touristSpotMarkers = [];
}

function showTouristSpotMarkers(spots) {
    if (!map || !Array.isArray(spots)) return;

    clearTouristSpotMarkers();

    spots.forEach(spot => {
        const { latitude, longitude, name, spot_type, description, requested_by } = spot;
        if (!latitude || !longitude) return;

        const popupHtml =
            `<strong>${name}</strong><br/>` +
            `Type: ${spot_type}<br/>` +
            (description ? `About: ${description}<br/>` : "") +
            (requested_by ? `By: ${requested_by}` : "");

        const marker = L.marker(
            [latitude, longitude],
            { icon: getTouristSpotIcon(spot_type) }
        )
        .bindPopup(popupHtml)
        .addTo(map);

        touristSpotMarkers.push(marker);
    });

    console.log(`⭐ ${touristSpotMarkers.length} tourist spots rendered`);
}
/* =========================
   ORIGINAL FUNCTIONS (UNCHANGED)
========================= */

// Initialize Map
function initMap(elementId, centerCoords, zoom = 13) {

    const el = document.getElementById(elementId);
    if (!el) {
        console.error("Map container not found:", elementId);
        return;
    }

    if (typeof L === 'undefined') {
        console.error("Leaflet not loaded");
        return;
    }

    if (map) return; // 🚫 DO NOT re-init

    map = L.map(elementId).setView(centerCoords, zoom);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(map);

    drawGeoFenceZone(centerCoords, 2000);
}

// Draw Geo-fence
function drawGeoFenceZone(center, radius) {
    if (!map) return;

    zoneCircle = L.circle(center, {
        color: '#00a8cc',
        fillColor: '#00a8cc',
        fillOpacity: 0.15,
        radius,
        weight: 2
    }).addTo(map);
}

// Move Geo-fence
function moveGeoFence(center) {
    if (!zoneCircle) return;
    zoneCircle.setLatLng(center);
}

function updateUserMarker(lat, lng, label = "You are here") {
    if (!map) return;

    const coords = [lat, lng];

    if (userMarker) {
        userMarker.setLatLng(coords);
    } else {
        userMarker = L.marker(coords).addTo(map);
    }

    // 🔥 MOVE GEO-FENCE WITH USER
    moveGeoFence(coords);

    userMarker.bindPopup(label);

    // ✅ Pan only once
    if (!hasCenteredOnce) {
        map.panTo(coords);
        hasCenteredOnce = true;
    }
}

// Visual States
function setDangerMode() {
    if (zoneCircle) {
        zoneCircle.setStyle({
            color: '#ff4757',
            fillColor: '#ff4757',
            fillOpacity: 0.3
        });
    }
}

function setSafeMode() {
    if (zoneCircle) {
        zoneCircle.setStyle({
            color: '#00a8cc',
            fillColor: '#00a8cc',
            fillOpacity: 0.15
        });
    }
}

/* =========================
   SERVICE MARKERS (UPDATED)
========================= */

// Utility: Check if service is currently available
function isServiceAvailable(service) {
    // Emergency services are always available
    if (service.category === "EMERGENCY") {
        return true;
    }

    if (!service.opening_time || !service.closing_time) {
        return true; // Assume available if times not set
    }

    const now = new Date();
    const currentTime = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
    
    return currentTime >= service.opening_time && currentTime <= service.closing_time;
}

function clearServiceMarkers() {
    serviceMarkers.forEach(marker => {
        if (map && marker) {
            map.removeLayer(marker);
        }
    });
    serviceMarkers = [];
}

function showServiceMarkers(services) {
    if (!map || !Array.isArray(services)) return;

    clearServiceMarkers();

    const bounds = [];   // 🔥 THIS WAS MISSING

    services.forEach(service => {
        const { id, latitude, longitude, name, type, category, emergency_type, opening_time, closing_time } = service;
        if (!latitude || !longitude) return;

        // 🚨 Use emergency_type for emergency services, otherwise use service type
        const iconType = (category === "EMERGENCY" && emergency_type) ? emergency_type : type;
        
        // Check availability
        const available = isServiceAvailable(service);
        const availabilityStatus = available ? "🟢 Open" : "🔴 Closed";
        const availabilityColor = available ? "#27ae60" : "#e74c3c";

        const marker = L.marker(
            [latitude, longitude],
            { icon: getServiceIcon(iconType) }
        )
        .bindPopup(
            `<strong>${name}</strong><br/>Type: ${type}<br/>
            <div style="margin: 8px 0; font-size: 12px; color: ${availabilityColor}; font-weight: 600;">
                ${availabilityStatus}
            </div>
            <div style="margin: 8px 0; font-size: 12px; color: #555;">
                <strong>⏰ Hours:</strong> ${opening_time} - ${closing_time}
            </div>
            <div id="marker-rating-${id}" style="margin: 8px 0; font-size: 12px;">Loading rating...</div>
            <button onclick="openFeedbackModal(${id}, '${name.replace(/'/g, "\\'")}');" style="
                background: #3498db;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 4px;
                cursor: pointer;
                margin-top: 8px;
                font-size: 12px;
                width: 100%;
            ">⭐ Rate Service</button>`
        )
        .addTo(map);

        // Add click event to marker itself to load rating
        marker.on('popupopen', function() {
            // Get service rating when popup is opened
            getServiceRating(id, function(rating) {
                const ratingContainer = document.getElementById(`marker-rating-${id}`);
                if (ratingContainer) {
                    if (rating.total_feedbacks > 0) {
                        ratingContainer.innerHTML = `
                            <strong>${displayRatingStars(rating.average_rating)}</strong>
                            <span style="margin-left: 5px;">${rating.average_rating.toFixed(1)}/5.0 (${rating.total_feedbacks} ${rating.total_feedbacks === 1 ? 'rating' : 'ratings'})</span>
                        `;
                    } else {
                        ratingContainer.innerHTML = '<em>No ratings yet</em>';
                    }
                }
            });
        });

        serviceMarkers.push(marker);
        bounds.push([latitude, longitude]);  // 🔥 collect for auto-zoom
    });

    // 🔥 Auto-center map to all services
    if (bounds.length > 0) {
        map.fitBounds(bounds, { padding: [50, 50] });
    }

    console.log(`📍 ${serviceMarkers.length} services rendered with icons`);
}


/* =========================
   TOURIST MAP ADAPTER
========================= */

const TouristMap = {
    init(elementId, coords, zoom = 13) {
        initMap(elementId, coords, zoom);
    },

    updateMarker(lat, lng) {
        updateUserMarker(lat, lng);
    },

    danger() {
        setDangerMode();
    },

    safe() {
        setSafeMode();
    },

    showServices(services) {
        showServiceMarkers(services);
    },
        // 🔥 ADD THIS
    showDangerZones(zones) {
        showDangerZones(zones);
    },
    showTouristSpots(spots) {
        showTouristSpotMarkers(spots);
    },
};
let dangerZoneCircles = [];

function clearDangerZones() {
    dangerZoneCircles.forEach(c => map.removeLayer(c));
    dangerZoneCircles = [];
}

function showDangerZones(zones) {
    if (!map || !Array.isArray(zones)) return;

    clearDangerZones();

    zones.forEach(zone => {
        // Format expiry time if available
        let expiryText = "";
        if (zone.until) {
            const untilDate = new Date(zone.until);
            const localTime = untilDate.toLocaleString();
            expiryText = `<br/>Expires: ${localTime}`;
        }

        const circle = L.circle([zone.lat, zone.lng], {
            radius: zone.radius || 200,
            color: "red",
            fillColor: "#ff4757",
            fillOpacity: 0.25
        })
        .bindPopup(
            `<strong>${zone.name}</strong><br/>
             Type: ${zone.type || "General"}${expiryText}`
        )
        .addTo(map);

        dangerZoneCircles.push(circle);
    });

    console.log(`⚠️ ${zones.length} danger zones rendered`);
}

/* =========================
   EXPOSE GLOBALLY
========================= */
window.TouristMap = TouristMap;
