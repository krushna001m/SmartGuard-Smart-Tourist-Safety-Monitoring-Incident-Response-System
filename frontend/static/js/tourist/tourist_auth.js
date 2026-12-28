document.addEventListener("DOMContentLoaded", () => {

    /* =========================
       MODAL HELPERS
    ========================= */
    window.openModal = (id) => {
        const modal = document.getElementById(id);
        if (modal) modal.style.display = "flex";
    };

    window.closeModal = (id) => {
        const modal = document.getElementById(id);
        if (modal) modal.style.display = "none";
    };

    window.switchModal = (from, to) => {
        closeModal(from);
        setTimeout(() => openModal(to), 200);
    };

    /* =========================
       TOAST NOTIFICATION
    ========================= */
    window.showToast = (msg) => {
        const toast = document.getElementById("toast");
        if (!toast) return;

        toast.innerText = msg;
        toast.classList.add("show");

        setTimeout(() => {
            toast.classList.remove("show");
        }, 3000);
    };

    /* =========================
       CLOSE MODAL ON BACKDROP
    ========================= */
    window.onclick = (e) => {
        if (e.target.classList?.contains("modal")) {
            e.target.style.display = "none";
        }
    };

    /* =========================
       AUTH CHECK (SESSION BASED)
    ========================= */
    function isLoggedIn() {
        const path = window.location.pathname;
        return path.includes("dashboard") || path.includes("profile");
    }

    window.checkAuth = function () {
        if (!isLoggedIn()) {
            console.warn("User not authenticated. Redirecting...");
            window.location.href = "/";
            return false;
        }
        return true;
    };

    /* =========================
       SIGNUP HANDLER (FIXED)
    ========================= */
    const signupForm = document.getElementById("signupForm");
    if (signupForm) {
        signupForm.addEventListener("submit", async (e) => {
            e.preventDefault();

            showToast("Creating account...");

            const formData = new FormData(signupForm);

            // 🔒 SAFETY CHECK (frontend level)
            if (
                !formData.get("name") ||
                !formData.get("email") ||
                !formData.get("age") ||
                !formData.get("gender") ||
                !formData.get("mobile") ||
                !formData.get("password")
            ) {
                showToast("All fields are required");
                return;
            }

            try {
                const res = await fetch("/signup", {
                    method: "POST",
                    body: formData
                });

                // Flask returns redirect on success
                if (res.redirected) {
                    window.location.href = res.url;
                } else {
                    showToast("Signup failed. Email may already exist.");
                }

            } catch (err) {
                console.error(err);
                showToast("Network error during signup.");
            }
        });
    }

    /* =========================
       LOGIN HANDLER (SAFE)
    ========================= */
    const loginForm = document.getElementById("loginForm");
    if (loginForm) {
        loginForm.addEventListener("submit", async (e) => {
            e.preventDefault();

            const formData = new FormData(loginForm);

            try {
                const res = await fetch("/login", {
                    method: "POST",
                    body: formData
                });

                const data = await res.json();

                if (!res.ok || data.status !== "success") {
                    throw new Error(data.message);
                }

                window.location.href = data.redirect;

            } catch (err) {
                alert(err.message);   // or showToast
            }
        });
    }



});
