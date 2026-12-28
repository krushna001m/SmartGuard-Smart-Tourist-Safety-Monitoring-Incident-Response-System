const TouristBackend = (() => {

    // Store current location and risk level for service filtering
    let currentLocation = null;
    let currentRiskLevel = "LOW";

    /* =========================
       UTILITY: Haversine Distance
    ========================= */
    function haversineDistance(lat1, lon1, lat2, lon2) {
        const R = 6371; // Earth radius in KM
        const dLat = (lat2 - lat1) * Math.PI / 180;
        const dLon = (lon2 - lon1) * Math.PI / 180;
        const a = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
            Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
            Math.sin(dLon / 2) * Math.sin(dLon / 2);
        const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
        return R * c; // Distance in KM
    }

    /* =========================
       UTILITY: Safety Rating
    ========================= */
    function getSafetyRating(riskLevel) {
        const ratingMap = {
            "HIGH": "Moderate",     // In high risk area, services are relatively safer
            "MEDIUM": "Safe",       // Medium risk, services are safer
            "LOW": "Very Safe"      // Low risk area, services are very safe
        };
        return ratingMap[riskLevel] || "Very Safe";
    }

    function getSafetyColor(riskLevel) {
        const colorMap = {
            "HIGH": "#ef5350",      // Red
            "MEDIUM": "#f9a825",    // Orange
            "LOW": "#2e7d32"        // Green
        };
        return colorMap[riskLevel] || "#2e7d32";
    }

    /* =========================
       LOCATION UPDATE (EXISTING)
    ========================= */
    function sendLocation(lat, lng) {
        // Update stored location
        currentLocation = { lat, lng };

        fetch('/api/update_location', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ lat, lng })
        })
            .then(r => {

                // 🚫 USER NOT AUTHENTICATED
                if (r.status === 401 || r.status === 302) {
                    console.warn("⚠️ Not authenticated. Skipping location update.");
                    return null;
                }

                // 🚫 ANY BACKEND ERROR
                if (!r.ok) {
                    console.warn("⚠️ Backend error:", r.status);
                    return null;
                }

                // 🚫 NOT JSON
                const type = r.headers.get("content-type");
                if (!type || !type.includes("application/json")) {
                    console.error("❌ Backend returned non-JSON response");
                    return null;
                }

                return r.json();
            })
            .then(data => {
                if (!data) return;
                handleLocationResponse(data);
            })
            .catch(err => console.error("Backend error:", err));
    }

    function handleLocationResponse(data) {

        // Store risk level for service filtering
        currentRiskLevel = data.risk || "LOW";

        // 🛑 Danger zone detected
        if (data.safe === false) {
            TouristUI.showDanger(data.message);

            // 🔴 Update map visual
            if (window.TouristMap) {
                TouristMap.danger();
            }
        }
        // ✅ Safe zone
        else {
            TouristUI.showSafe();

            // 🟢 Update map visual
            if (window.TouristMap) {
                TouristMap.safe();
            }
        }

        // 🤖 AI Recommendations
        if (window.TouristRecommendations) {
            TouristRecommendations.update({
                riskLevel: data.risk || "LOW",
                safetySuggestions: data.safety_suggestions || data.suggestions || [],
                suggestedServices: data.suggested_services || []
            });
        }

        // 🛡️ Update nearby safe services display
        displayNearbyServices();
    }

    function fetchDangerZones() {
        fetch("/api/tourist/danger-zones")
            .then(res => res.json())
            .then(zones => {
                // 🔒 SAFETY CHECK: Ensure map is ready before rendering
                if (!window.TouristMap) {
                    console.warn("⚠️ TouristMap not available yet. Danger zones will not be displayed.");
                    return;
                }

                if (typeof TouristMap.showDangerZones === "function") {
                    TouristMap.showDangerZones(zones);
                } else {
                    console.warn("⚠️ TouristMap.showDangerZones not available");
                }
            })
            .catch(err => console.error("Danger zone fetch error:", err));
    }

    /* =========================
       CHECK IF SERVICE IN DANGER ZONE
    ========================= */
    function isServiceInDangerZone(service, dangerZones) {
        // Check if service is inside any danger zone
        return dangerZones.some(zone => {
            const dist = haversineDistance(
                service.latitude,
                service.longitude,
                zone.lat,
                zone.lng
            );
            // Convert radius from meters to KM if needed
            const radiusKm = (zone.radius || zone.radius_km || 0) / 1000;
            return dist <= radiusKm;
        });
    }

    /* =========================
       CHECK IF SERVICE IS CURRENTLY AVAILABLE
    ========================= */
    function isServiceCurrentlyAvailable(service) {
        // If emergency service, always consider it available (24/7)
        if (service.category === "EMERGENCY") {
            return true;
        }

        if (!service.opening_time || !service.closing_time) {
            console.warn(`⚠️ Service "${service.name}" has no availability times set - assuming available`);
            return true;
        }

        // Get current time in HH:MM format
        const now = new Date();
        const currentTime = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;

        // Parse opening and closing times
        const opening = service.opening_time; // "HH:MM" format
        const closing = service.closing_time;  // "HH:MM" format

        // Compare times as strings (works correctly for 24-hour format)
        const isOpen = currentTime >= opening && currentTime <= closing;

        if (!isOpen) {
            console.log(`⏰ Service "${service.name}" is closed (open: ${opening}-${closing}, current: ${currentTime})`);
        }

        return isOpen;
    }

    /* =========================
       DISPLAY NEARBY SAFE SERVICES
    ========================= */
    function displayNearbyServices() {
        // Only display if we have a current location
        if (!currentLocation) {
            console.warn("⚠️ No current location available for service display");
            return;
        }

        // Fetch both services and danger zones in parallel
        Promise.all([
            fetch('/api/tourist/services').then(r => r.ok ? r.json() : null),
            fetch('/api/tourist/danger-zones').then(r => r.ok ? r.json() : null)
        ])
            .then(([services, dangerZones]) => {
                if (!services || !Array.isArray(services)) {
                    console.warn("⚠️ No services available");
                    return;
                }

                dangerZones = dangerZones || [];

                // 🚫 Filter out services based on multiple criteria
                const safeServices = services.filter(svc => {
                    // Exclude emergency services
                    if (svc.category === "EMERGENCY") {
                        console.log(`⚠️ Service "${svc.name}" is an emergency service - excluding from suggestions`);
                        return false;
                    }

                    // Exclude services that are closed
                    if (!isServiceCurrentlyAvailable(svc)) {
                        return false;
                    }

                    // Exclude services in danger zones
                    const inDanger = isServiceInDangerZone(svc, dangerZones);
                    if (inDanger) {
                        console.log(`⚠️ Service "${svc.name}" is in a danger zone - excluding from suggestions`);
                        return false;
                    }

                    return true;
                });

                // Calculate distance for each safe service
                const servicesWithDistance = safeServices.map(svc => ({
                    ...svc,
                    distance: haversineDistance(
                        currentLocation.lat,
                        currentLocation.lng,
                        svc.latitude,
                        svc.longitude
                    )
                }));

                // Sort by distance and take top 3
                const nearbyServices = servicesWithDistance
                    .sort((a, b) => a.distance - b.distance)
                    .slice(0, 3);

                // Render to safe-services-list
                renderSafeServicesList(nearbyServices);
            })
            .catch(err => console.error("Service display error:", err));
    }

    /* =========================
       RENDER SAFE SERVICES LIST
    ========================= */
    function renderSafeServicesList(services) {
        const listEl = document.getElementById("safe-services-list");
        if (!listEl) {
            console.warn("⚠️ safe-services-list element not found");
            return;
        }

        listEl.innerHTML = ""; // Clear existing

        if (!services || services.length === 0) {
            listEl.innerHTML = '<li>No nearby services available</li>';
            return;
        }

        services.forEach(svc => {
            const li = document.createElement("li");
            const distanceStr = svc.distance < 1
                ? (svc.distance * 1000).toFixed(0) + "m"
                : svc.distance.toFixed(1) + "km";

            const safetyRating = getSafetyRating(currentRiskLevel);
            const safetyColor = getSafetyColor(currentRiskLevel);

            li.innerHTML = `
                <strong>${svc.name}</strong> — ${distanceStr}
                <span style="color:${safetyColor}; font-weight:600;">(${safetyRating})</span>
            `;

            listEl.appendChild(li);
        });
    }

    /* =========================
       SERVICES FETCH (NEW)
    ========================= */
    function fetchServices() {
        fetch('/api/tourist/services')
            .then(r => {

                // 🚫 USER NOT AUTHENTICATED
                if (r.status === 401 || r.status === 302) {
                    console.warn("⚠️ Not authenticated. Cannot load services.");
                    return null;
                }

                if (!r.ok) {
                    console.warn("⚠️ Service fetch failed:", r.status);
                    return null;
                }

                const type = r.headers.get("content-type");
                if (!type || !type.includes("application/json")) {
                    console.error("❌ Services API returned non-JSON response");
                    return null;
                }

                return r.json();
            })
            .then(services => {
                if (!services) return;

                // 🔒 SAFETY CHECK: Ensure map is ready before rendering
                if (!window.TouristMap) {
                    console.warn("⚠️ TouristMap not available yet. Services will not be displayed.");
                    return;
                }

                if (typeof TouristMap.showServices === "function") {
                    TouristMap.showServices(services);
                } else {
                    console.warn("⚠️ TouristMap.showServices not available");
                }
            })
            .catch(err => console.error("Service fetch error:", err));
    }
    function fetchTouristSpots() {
        fetch('/api/tourist/spots')
            .then(r => {
                if (r.status === 401 || r.status === 302) {
                    console.warn("⚠️ Not authenticated. Cannot load tourist spots.");
                    return null;
                }

                if (!r.ok) {
                    console.warn("⚠️ Tourist spot fetch failed:", r.status);
                    return null;
                }

                const type = r.headers.get("content-type");
                if (!type || !type.includes("application/json")) {
                    console.error("❌ Tourist spots API returned non-JSON response");
                    return null;
                }

                return r.json();
            })
            .then(spots => {
                if (!spots) return;

                // 🔒 SAFETY CHECK: Ensure map is ready before rendering
                if (!window.TouristMap) {
                    console.warn("⚠️ TouristMap not available yet. Tourist spots will not be displayed.");
                    return;
                }

                if (typeof TouristMap.showTouristSpots === "function") {
                    TouristMap.showTouristSpots(spots);
                } else {
                    console.warn("⚠️ TouristMap.showTouristSpots not available");
                }
            })
            .catch(err => console.error("Tourist spots fetch error:", err));
    }
    return {
        sendLocation,
        fetchServices,
        fetchTouristSpots,
        fetchDangerZones,
        displayNearbyServices  // ✅ expose for location updates
    };

})();

/* ✅ EXPOSE MODULE GLOBALLY */
window.TouristBackend = TouristBackend;
