from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


# =====================================================
# USER
# =====================================================
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    
    # 🔥 NEW FIELDS
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    mobile = db.Column(db.String(15))
    
    password = db.Column(db.String(200), nullable=False)

    # Safety Profile
    blood_type = db.Column(db.String(5))
    allergies = db.Column(db.Text)
    emergency_contact = db.Column(db.String(100))
    medical_conditions = db.Column(db.String(200))

    # Blockchain Data Hash
    medical_data_hash = db.Column(db.String(66), default=None)

    def __repr__(self):
        return f'<User {self.email}>'



# =====================================================
# LOCATION LOG (TOURIST TRACKING)
# =====================================================
class LocationLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_safe = db.Column(db.Boolean, default=True)


# =====================================================
# INCIDENT REPORT
# =====================================================
class IncidentReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    incident_type = db.Column(db.String(50))  # e.g., Medical, Theft

    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

    resolved = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


# =====================================================
# DANGER ZONE (USED BY TOURIST + RECOMMENDATIONS)
# =====================================================
class DangerZone(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

    # Radius in KM (used by geo_fence_service)
    radius_km = db.Column(db.Float, nullable=False)

    # LOW / MEDIUM / HIGH
    risk_level = db.Column(db.String(10), nullable=False)

    # Source of zone (Service Provider / Police / Dataset / Manual)
    source = db.Column(db.String(100), nullable=False)

    # 🔥 NEW: Link to reported_danger_zones
    # NULL → manual/admin-created zones
    # NOT NULL → service-reported zones
    reported_zone_id = db.Column(db.Integer, nullable=True)

    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    active = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f"<DangerZone {self.name} ({self.risk_level})>"
