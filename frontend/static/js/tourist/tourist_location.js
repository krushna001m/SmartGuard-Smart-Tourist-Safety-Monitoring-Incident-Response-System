console.log("📦 tourist_location.js EXECUTED");

const TouristLocation = (() => {

    let mapReady = false;
    let mapReadyCallbacks = []; // 🆕 Queue for callbacks waiting for map init

    // 🔒 Track best accuracy to avoid location downgrade
    let bestAccuracy = Infinity;
    let lastLocation = null;

    function start() {
        console.log("📍 TouristLocation.start() called");

        if (!navigator.geolocation) {
            console.warn("Geolocation not supported");
            initFallback();
            return;
        }

        navigator.geolocation.getCurrentPosition(
            onSuccess,
            onFail,
            {
                enableHighAccuracy: false,
                timeout: 20000,
                maximumAge: 60000
            }
        );
    }

    function onSuccess(pos) {
        const { latitude, longitude, accuracy } = pos.coords;

        // ✅ Lock initial best fix
        bestAccuracy = accuracy;

        initMapOnce(latitude, longitude);
        updateAll(latitude, longitude);
        watch();
    }

    function onFail(err) {
        console.warn("GPS failed, using fallback", err);
        initFallback();
    }

    function watch() {
        navigator.geolocation.watchPosition(
            pos => {
                const { latitude, longitude, accuracy } = pos.coords;

                // ❌ Ignore worse location updates
                if (accuracy > bestAccuracy) {
                    console.warn("📍 Ignoring worse location update:", accuracy);
                    return;
                }

                bestAccuracy = accuracy;
                updateAll(latitude, longitude);
            },
            err => console.error("Watch error", err),
            {
                enableHighAccuracy: false,
                maximumAge: 5000
            }
        );
    }

    function initFallback() {
        const lat = 18.5204;
        const lng = 73.8567;

        // ⚠️ Fallback is low confidence — do NOT override bestAccuracy
        initMapOnce(lat, lng);
        updateAll(lat, lng);
        TouristUI.showWarning("⚠️ Using approximate location");
    }

    function initMapOnce(lat, lng) {
        if (mapReady) return;
        TouristMap.init('dashboard-map', [lat, lng], 15);
        mapReady = true;

        // 🔥 Execute all queued callbacks now that map is ready
        console.log(`🗺️ Map ready. Executing ${mapReadyCallbacks.length} queued callbacks...`);
        mapReadyCallbacks.forEach(callback => {
            try {
                callback();
            } catch (err) {
                console.error("Map ready callback error:", err);
            }
        });
        mapReadyCallbacks = []; // Clear the queue
    }

    function updateAll(lat, lng) {
        TouristMap.updateMarker(lat, lng);
        TouristUI.updateLocationText(lat, lng);
        TouristBackend.sendLocation(lat, lng);
        lastLocation = { lat, lng };

        // 🌦️ Weather update (SAFE & OPTIONAL)
        if (window.TouristWeather) {
            TouristWeather.update(lat, lng);
        }
    }


    function getLastLocation() {
        return lastLocation;
    }

    // 🆕 Register callback to execute when map is ready
    function onMapReady(callback) {
        if (mapReady) {
            // Map already initialized, execute immediately
            callback();
        } else {
            // Queue for later execution
            mapReadyCallbacks.push(callback);
        }
    }

    return { start, getLastLocation, onMapReady };

})();

/* ✅ EXPOSE */
window.TouristLocation = TouristLocation;
