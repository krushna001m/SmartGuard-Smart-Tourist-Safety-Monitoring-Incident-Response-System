document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("admin-login-form");
    if (!form) return;

    form.addEventListener("submit", (e) => {

        const username = document.getElementById("username").value.trim();
        const password = document.getElementById("password").value.trim();

        if (!username || !password) {
            e.preventDefault();
            alert("Username and password are required");
            return;
        }
    });
});
