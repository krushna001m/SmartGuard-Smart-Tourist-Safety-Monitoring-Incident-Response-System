import os
from flask import Flask, session, request, redirect, url_for
from flask_login import LoginManager

from backend.config import Config
from backend.models.db_schema import db

# =========================
# LOGIN MANAGER
# =========================
login_manager = LoginManager()

# Default fallback (tourist)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'


def create_app():
    # =========================
    # PATH CONFIG
    # =========================
    basedir = os.path.abspath(os.path.dirname(__file__))

    template_dir = os.path.abspath(
        os.path.join(basedir, '..', 'frontend', 'templates')
    )

    static_dir = os.path.abspath(
        os.path.join(basedir, '..', 'frontend', 'static')
    )

    # =========================
    # APP INIT
    # =========================
    app = Flask(
        __name__,
        template_folder=template_dir,
        static_folder=static_dir
    )

    app.config.from_object(Config)

    # =========================
    # EXTENSIONS INIT
    # =========================
    db.init_app(app)
    login_manager.init_app(app)

    # =========================
    # CORE (TOURIST) MODULES
    # =========================
    from backend.routes.auth import auth_bp
    from backend.routes.monitoring import monitoring_bp
    from backend.routes.recommendation import recommendation_bp
    from backend.routes.emergency import emergency_bp
    from backend.routes.profile import profile_bp   # ✅ ADDED
    
    from backend.routes.service_profile import service_profile_bp
    from backend.routes.userinfo import userinfo_bp
    app.register_blueprint(userinfo_bp)

    app.register_blueprint(auth_bp)
    app.register_blueprint(monitoring_bp)
    app.register_blueprint(recommendation_bp)
    app.register_blueprint(emergency_bp)
    app.register_blueprint(profile_bp)               # ✅ ADDED
    app.register_blueprint(service_profile_bp)

    # =========================
    # 🔥 TOURIST SERVICES (STEP 2)
    # =========================
    from backend.routes.tourist_service import tourist_services_bp
    app.register_blueprint(tourist_services_bp)

    # =========================
    # 💬 FEEDBACK MODULE
    # =========================
    from backend.routes.feedback import feedback_bp
    app.register_blueprint(feedback_bp)

    # =========================
    # SERVICE PROVIDER MODULE
    # =========================
    from backend.routes.service_auth import service_auth_bp
    from backend.routes.service_dashboard import service_dashboard_bp

    app.register_blueprint(service_auth_bp)
    app.register_blueprint(service_dashboard_bp)

    # =========================
    # ADMIN MODULE
    # =========================
    from backend.routes.admin import admin_bp,admin_alert_bp
    from backend.routes.admin_auth import admin_auth_bp

    app.register_blueprint(admin_bp)
    app.register_blueprint(admin_auth_bp)
    app.register_blueprint(admin_alert_bp)
    # =========================
    # USER LOADER (MULTI ROLE)
    # =========================
    @login_manager.user_loader
    def load_user(user_id):
        """
        Supports:
        - Tourist
        - Service
        - Admin
        Role-aware & backward compatible
        """
        role = session.get("role")

        try:
            if role == "tourist":
                from backend.models.db_schema import User
                return User.query.get(int(user_id))

            if role == "service":
                from backend.models.service_models import Service
                return Service.query.get(int(user_id))

            if role == "admin":
                from backend.models.admin_model import Admin
                return Admin.query.get(int(user_id))
        except Exception:
            pass

        # -------------------------
        # Fallback for old sessions
        # -------------------------
        try:
            from backend.models.db_schema import User
            user = User.query.get(int(user_id))
            if user:
                session["role"] = "tourist"
                return user
        except Exception:
            pass

        try:
            from backend.models.service_models import Service
            service = Service.query.get(int(user_id))
            if service:
                session["role"] = "service"
                return service
        except Exception:
            pass

        try:
            from backend.models.admin_model import Admin
            admin = Admin.query.get(int(user_id))
            if admin:
                session["role"] = "admin"
                return admin
        except Exception:
            pass

        return None

    # =========================
    # ROLE-AWARE UNAUTHORIZED REDIRECT
    # =========================
    @login_manager.unauthorized_handler
    def unauthorized():
        path = request.path

        if path.startswith('/admin'):
            return redirect(url_for("admin_auth.admin_login"))

        if path.startswith('/service'):
            return redirect(url_for("service_auth.service_login_page"))

        return redirect(url_for('auth.login'))

    return app
