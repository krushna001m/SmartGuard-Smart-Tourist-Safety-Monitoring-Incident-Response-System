// NOTE: This code has been commented out because the service_info.html template
// already has inline JavaScript that correctly loads the service information.
// This duplicate code was trying to access non-existent DOM elements, causing errors.

/*
document.addEventListener("DOMContentLoaded", async () => {
    try {
        const res = await fetch("/service/api/info");
        const data = await res.json();

        document.getElementById("info-name").innerText = data.service_name;
        document.getElementById("info-email").innerText = data.email;
        document.getElementById("info-category").innerText = data.service_category;
        
        // Set timing information
        document.getElementById("info-opening-time").innerText = data.opening_time || "09:00";
        document.getElementById("closing-time-text").innerText = data.closing_time || "21:00";
        
        // Set input values for editing
        document.getElementById("opening-time-input").value = data.opening_time || "09:00";
        document.getElementById("closing-time-input").value = data.closing_time || "21:00";

        if (data.service_category === "EMERGENCY") {
            document.getElementById("row-emergency-type").style.display = "table-row";
            document.getElementById("info-emergency-type").innerText = data.emergency_type;
        } else {
            document.getElementById("row-service-type").style.display = "table-row";
            document.getElementById("info-service-type").innerText = data.service_type;
        }

        // Add edit button listener
        document.getElementById("toggle-timing-btn").addEventListener("click", () => {
            document.getElementById("timing-edit-section").style.display = "block";
        });

    } catch (err) {
        console.error("Failed to load service info:", err);
        alert("Could not load service information");
    }
});
*/

// Save timing changes
async function saveTiming() {
    const openingTime = document.getElementById("opening-time-input").value;
    const closingTime = document.getElementById("closing-time-input").value;

    if (!openingTime || !closingTime) {
        alert("Please select both opening and closing times");
        return;
    }

    if (openingTime >= closingTime) {
        alert("Opening time must be before closing time");
        return;
    }

    try {
        const res = await fetch("/service/api/info", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                opening_time: openingTime,
                closing_time: closingTime
            })
        });

        const data = await res.json();

        if (res.ok) {
            alert(data.message || "Service timing updated successfully");

            // Update display
            document.getElementById("info-opening-time").innerText = data.opening_time;
            document.getElementById("closing-time-text").innerText = data.closing_time;

            // Hide edit section
            document.getElementById("timing-edit-section").style.display = "none";
        } else {
            alert(data.error || "Failed to update timing");
        }
    } catch (err) {
        console.error("Error saving timing:", err);
        alert("Could not save changes");
    }
}

// Cancel editing
function cancelEdit() {
    document.getElementById("timing-edit-section").style.display = "none";
}


