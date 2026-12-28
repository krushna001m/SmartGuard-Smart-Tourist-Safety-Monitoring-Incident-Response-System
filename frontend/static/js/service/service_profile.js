/**
 * Service Profile (Backend Integrated)
 * -----------------------------------
 * Fetches and saves service AI attributes using backend APIs
 */

/* =========================
   LOAD EXISTING PROFILE
========================= */
document.addEventListener("DOMContentLoaded", () => {
    fetch("/service/profile/data")   // ✅ FIXED
        .then(res => res.json())
        .then(data => {
            if (!data || Object.keys(data).length === 0) return;

            document.getElementById("activity_type").value = data.activity_type || "";
            document.getElementById("food_type").value = data.food_type || "na";
            document.getElementById("budget_level").value = data.budget_level || 3;
            document.getElementById("crowd_level").value = data.crowd_level || 3;
            document.getElementById("mobility_support").value = data.mobility_support || "yes";
            document.getElementById("safety_notes").value = data.safety_notes || "";
        })
        .catch(() => {
            console.warn("No existing service profile found (first time setup)");
        });
});


/* =========================
   SAVE / UPDATE PROFILE
========================= */
document.getElementById("service-profile-form")
    .addEventListener("submit", function (e) {

    e.preventDefault();

    const serviceProfile = {
        activity_type: document.getElementById("activity_type").value,
        food_type: document.getElementById("food_type").value,
        budget_level: document.getElementById("budget_level").value,
        crowd_level: document.getElementById("crowd_level").value,
        mobility_support: document.getElementById("mobility_support").value,
        safety_notes: document.getElementById("safety_notes").value
    };

    fetch("/service/profile/data", {   // ✅ FIXED
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(serviceProfile)
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message || "Service profile saved successfully ✔");
    })
    .catch(() => {
        alert("Failed to save service profile. Please try again.");
    });
});
