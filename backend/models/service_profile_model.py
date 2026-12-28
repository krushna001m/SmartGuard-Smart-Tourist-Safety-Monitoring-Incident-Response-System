from backend.models.db_schema import db
from datetime import datetime

class ServiceProfile(db.Model):
    __tablename__ = "service_profiles"

    id = db.Column(db.Integer, primary_key=True)

    service_id = db.Column(
        db.Integer,
        db.ForeignKey("service.id"),
        nullable=False,
        unique=True
    )

    # AI-relevant attributes
    activity_type = db.Column(db.String(50))        # cultural / adventure / nature / leisure
    food_type = db.Column(db.String(30))            # veg / non-veg / cafe / na
    budget_level = db.Column(db.Integer)            # 1–5
    crowd_level = db.Column(db.Integer)             # 1–5
    mobility_support = db.Column(db.String(20))     # yes / limited / no

    safety_notes = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    def __repr__(self):
        return f"<ServiceProfile service_id={self.service_id}>"
