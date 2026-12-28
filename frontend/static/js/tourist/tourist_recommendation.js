/**
 * Tourist Recommendation Module
 * ------------------------------
 * Handles AI safety recommendations UI
 * Replaces legacy updateRecommendations()
 */

window.TouristRecommendations = (() => {

    function update(payload, riskLevel) {
        const list = document.getElementById("rec-list");
        if (!list) {
            console.warn("⚠️ Recommendation list element not found");
            return;
        }

        // Clear existing content
        list.innerHTML = "";

        // Backward compatible payload handling:
        // - old: update(suggestionsArray, riskLevel)
        // - new: update({ riskLevel, safetySuggestions, suggestedServices })
        const isObjectPayload = payload && typeof payload === "object" && !Array.isArray(payload);
        const resolvedRiskLevel = isObjectPayload ? (payload.riskLevel || "LOW") : (riskLevel || "LOW");
        const safetySuggestions = isObjectPayload ? (payload.safetySuggestions || []) : (payload || []);
        const suggestedServices = isObjectPayload ? (payload.suggestedServices || []) : [];

        // Risk level header
        const header = document.createElement("li");
        header.innerHTML = `<strong>Risk Level: ${resolvedRiskLevel}</strong>`;
        header.style.marginBottom = "6px";
        list.appendChild(header);

        // -------------------------
        // Safety recommendations
        // -------------------------
        const safetyHeader = document.createElement("li");
        safetyHeader.innerHTML = `<strong>Safety Tips</strong>`;
        safetyHeader.style.marginTop = "8px";
        list.appendChild(safetyHeader);

        if (!Array.isArray(safetySuggestions) || safetySuggestions.length === 0) {
            const li = document.createElement("li");
            li.innerText = "No specific safety tips right now.";
            list.appendChild(li);
        } else {
            safetySuggestions.forEach(tip => {
                const li = document.createElement("li");
                li.innerText = "• " + tip;
                list.appendChild(li);
            });
        }

        // -------------------------
        // Suggested services
        // -------------------------
        const servicesHeader = document.createElement("li");
        servicesHeader.innerHTML = `<strong>Suggested Services</strong>`;
        servicesHeader.style.marginTop = "10px";
        list.appendChild(servicesHeader);

        if (!Array.isArray(suggestedServices) || suggestedServices.length === 0) {
            const li = document.createElement("li");
            li.innerText = "No nearby service suggestions yet.";
            list.appendChild(li);
        } else {
            suggestedServices.forEach(svc => {
                const li = document.createElement("li");
                li.innerText = "• " + svc;
                list.appendChild(li);
            });
        }
    }

    return {
        update
    };

})();
