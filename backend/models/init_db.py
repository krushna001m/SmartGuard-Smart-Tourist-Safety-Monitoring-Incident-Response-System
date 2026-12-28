from backend.app import create_app
from backend.models.db_schema import db

# 🔥 IMPORT ALL MODELS (CRITICAL)
from backend.models.service_models import Service, ServiceLocation
from backend.models.reported_zone import ReportedDangerZone
from backend.models.preference_model import TouristPreference
from backend.models.service_profile_model import ServiceProfile  # ✅ ADD THIS
from backend.models.sos_alert_model import SOSAlert

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        print("Database created successfully!")
