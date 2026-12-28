from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from werkzeug.security import check_password_hash
from backend.models.admin_model import Admin

admin_auth_bp = Blueprint(
    "admin_auth",
    __name__,
    url_prefix="/admin"
)

# =========================
# ADMIN LOGIN (ROOT /admin)
# =========================
@admin_auth_bp.route("/", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("admin")
        password = request.form.get("password")

        admin = Admin.query.filter_by(username=username).first()

        if not admin or not check_password_hash(admin.password, password):
            flash("Invalid admin credentials", "danger")
            return redirect(url_for("admin_auth.admin_login"))

        login_user(admin)
        return redirect(url_for("admin.admin_dashboard"))

    return render_template("admin/login.html")


# =========================
# OPTIONAL: /admin/login (ALIAS)
# =========================
@admin_auth_bp.route("/login", methods=["GET", "POST"])
def admin_login_alias():
    return admin_login()


# =========================
# ADMIN LOGOUT
# =========================
@admin_auth_bp.route("/logout")
@login_required
def admin_logout():
    logout_user()
    return redirect(url_for("admin_auth.admin_login"))
