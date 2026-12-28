from backend.models.db_schema import db
from flask_login import UserMixin
from datetime import datetime, time

# =========================
# SERVICE MODEL
# =========================

class Service(UserMixin, db.Model):
    __tablename__ = "service"

    id = db.Column(db.Integer, primary_key=True)

    service_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

    service_type = db.Column(db.String(50))
    # HOTEL, ACTIVITY, RESTAURANT, etc.

    # 🔥 NEW (SAFE ADDITIONS)
    service_category = db.Column(
        db.String(20),
        default="NON_EMERGENCY"
    )
    # NON_EMERGENCY / EMERGENCY

    emergency_type = db.Column(
        db.String(50),
        nullable=True
    )
    # POLICE / HOSPITAL / AMBULANCE / FIRE

    # 0 = Pending | 1 = Approved | 2 = Rejected
    approved = db.Column(db.Integer, default=0, nullable=False)

    # Service Availability Timing
    opening_time = db.Column(db.Time, default=lambda: time(9, 0, 0))
    closing_time = db.Column(db.Time, default=lambda: time(21, 0, 0))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Flask-Login requirement
    def get_id(self):
        return str(self.id)

    def __repr__(self):
        return (
            f"<Service id={self.id} "
            f"name={self.service_name} "
            f"category={self.service_category} "
            f"emergency_type={self.emergency_type} "
            f"status={self.approved}>"
        )


# =========================
# SERVICE LOCATION MODEL
# =========================
class ServiceLocation(db.Model):
    __tablename__ = "service_location"

    id = db.Column(db.Integer, primary_key=True)

    service_id = db.Column(
        db.Integer,
        db.ForeignKey("service.id"),
        nullable=False
    )

    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f"<ServiceLocation service_id={self.service_id} ({self.latitude}, {self.longitude})>"
