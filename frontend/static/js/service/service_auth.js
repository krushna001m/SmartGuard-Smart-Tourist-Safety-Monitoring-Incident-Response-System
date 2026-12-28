document.addEventListener("DOMContentLoaded", () => {

    const signupForm = document.getElementById("service-signup-form");
    const loginForm = document.getElementById("service-login-form");
    // =========================
    // SERVICE SIGNUP (REAL) ✅ FIXED
    // =========================
    if (signupForm) {
        signupForm.addEventListener("submit", async (e) => {
            e.preventDefault();

            const service_category = document.getElementById("service_category").value;
            const emergency_type = document.getElementById("emergency_type").value;
            const service_type = document.getElementById("serviceType").value;

            const payload = {
                service_name: document.getElementById("serviceName").value.trim(),
                email: document.getElementById("email").value.trim(),
                password: document.getElementById("password").value,
                service_type: service_type,
                service_category: service_category,
                emergency_type: service_category === "EMERGENCY" ? emergency_type : null
            };

            console.log("Signup payload:", payload); // 🔍 debug

            try {
                const res = await fetch("/service/api/signup", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                });

                const data = await res.json();

                if (!res.ok || data.status !== "success") {
                    throw new Error(data.message || "Signup failed");
                }

                alert("✅ Signup successful.\nPlease login to continue.");
                window.location.href = "/service/login";

            } catch (err) {
                console.error("Signup error:", err);
                alert("❌ Signup failed. Please try again.");
            }
        });
    }

    // =========================
    // SERVICE LOGIN (REAL)
    // =========================
    if (loginForm) {
        loginForm.addEventListener("submit", async (e) => {
            e.preventDefault();

            const payload = {
                email: document.getElementById("email").value.trim(),
                password: document.getElementById("password").value
            };

            try {
                const res = await fetch("/service/api/login", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                });

                const data = await res.json();

                if (!res.ok || data.status !== "success") {
                    throw new Error("Invalid credentials");
                }

                // 🔐 Store service session info
                localStorage.setItem("service_logged_in", "true");
                localStorage.setItem("service_id", data.service_id);
                localStorage.setItem("service_approved", data.approved);

                // Redirect to dashboard
                window.location.href = "/service/dashboard";

            } catch (err) {
                console.error("Login error:", err);
                alert("❌ Login failed. Check email/password.");
            }
        });
    }
});
function serviceLogout() {
    localStorage.removeItem("service_logged_in");
    localStorage.removeItem("service_id");
    localStorage.removeItem("service_approved");
}
