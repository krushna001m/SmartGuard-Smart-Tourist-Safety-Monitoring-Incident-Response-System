/**
 * Tourist Bootstrap
 * -----------------
 * Entry point for Tourist Dashboard
 * Responsible for initializing all tourist-side features
 */

(function () {

    let initialized = false; // 🔒 prevent double init

    document.addEventListener('DOMContentLoaded', () => {

        if (initialized) {
            console.warn("⚠️ Tourist bootstrap already initialized");
            return;
        }
        initialized = true;

        // 🔐 Auth guard (shared auth.js)
        if (typeof checkAuth !== "function" || !checkAuth()) {
            console.warn("❌ Authentication failed or checkAuth missing");
            return;
        }

        console.log("✅ Tourist authenticated. Initializing modules...");

        // 📍 Location & Map
        if (window.TouristLocation && typeof TouristLocation.start === "function") {
            console.log("📍 Starting TouristLocation...");
            TouristLocation.start();
        } else {
            console.error("❌ TouristLocation module not loaded");
        }

        // 🚨 SOS
        if (window.TouristSOS && typeof TouristSOS.init === "function") {
            console.log("🚨 Initializing SOS module...");
            TouristSOS.init();
        } else {
            console.error("❌ TouristSOS module not loaded");
        }

        // 🔥 WAIT FOR MAP TO BE READY BEFORE LOADING DATA
        // This prevents the race condition where data fetch happens before map exists
        if (window.TouristLocation && typeof TouristLocation.onMapReady === "function") {
            TouristLocation.onMapReady(() => {
                console.log("🗺️ Map is ready! Loading all map data...");

                // ⭐ LOAD TOURIST SPOTS FOR TOURIST
                if (window.TouristBackend && typeof TouristBackend.fetchTouristSpots === "function") {
                    console.log("⭐ Loading tourist spots for tourist...");
                    TouristBackend.fetchTouristSpots();
                } else {
                    console.warn("⚠️ TouristBackend.fetchTouristSpots not available");
                }

                // 🗺️ LOAD SERVICES FOR TOURIST
                if (window.TouristBackend && typeof TouristBackend.fetchServices === "function") {
                    console.log("🗺️ Loading available services for tourist...");
                    TouristBackend.fetchServices();
                } else {
                    console.warn("⚠️ TouristBackend.fetchServices not available");
                }

                // ⚠️ LOAD ALL DANGER ZONES FOR TOURIST
                if (window.TouristBackend && typeof TouristBackend.fetchDangerZones === "function") {
                    console.log("⚠️ Loading danger zones for tourist...");
                    TouristBackend.fetchDangerZones();
                } else {
                    console.warn("⚠️ TouristBackend.fetchDangerZones not available");
                }
            });
        } else {
            console.error("❌ TouristLocation.onMapReady not available");
        }


    });

})();
