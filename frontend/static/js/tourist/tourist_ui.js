const TouristUI = (() => {

    function updateLocationText(lat, lng) {
        const el = document.getElementById('location-text');
        if (el) {
            el.innerText = `Lat: ${lat.toFixed(4)}, Lng: ${lng.toFixed(4)}`;
        }
    }

    let dangerAlertShown = false; // 🔒 one-time flag

    function showDanger(message) {
        setBadge("DANGER", "danger");
        setMessage(message || "⚠️ Dangerous area detected", "red");

        // 🔥 Show alert only once per page load
        if (!dangerAlertShown) {
            alert("⚠️ You have entered a danger zone!");
            dangerAlertShown = true;
        }
    }


    function showSafe() {
        setBadge("SAFE", "safe");
        setMessage("Within safe zone perimeter.", "green");
    }

    function showWarning(msg) {
        setMessage(msg, "orange");
        showToast(msg, "warning");
    }

    function setBadge(text, cls) {
        const badge = document.getElementById("status-badge");
        if (badge) {
            badge.innerText = text;
            badge.className = `status-indicator ${cls}`;
        }
    }

    function setMessage(msg, color) {
        const el = document.getElementById("geo-fence-msg");
        if (el) {
            el.innerText = msg;
            el.style.color = color;
        }
    }

    // 🔔 REAL POPUP SYSTEM
    function showToast(message, type = "danger") {
        const toast = document.createElement("div");
        toast.className = `tourist-toast ${type}`;
        toast.innerText = message;

        document.body.appendChild(toast);

        // animate in
        setTimeout(() => toast.classList.add("show"), 50);

        // remove after 5s
        setTimeout(() => {
            toast.classList.remove("show");
            setTimeout(() => toast.remove(), 500);
        }, 5000);
    }

    return {
        updateLocationText,
        showDanger,
        showSafe,
        showWarning
    };

})();
