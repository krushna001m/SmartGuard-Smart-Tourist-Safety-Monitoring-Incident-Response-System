from backend.models.db_schema import db
from datetime import datetime

class ReportedTouristSpot(db.Model):
    __tablename__ = "reported_tourist_spots"

    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.Integer, nullable=False)

    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    spot_type = db.Column(db.String(50), nullable=False)

    approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "service_id": self.service_id,
            "name": self.name,
            "description": self.description,
            "lat": self.latitude,
            "lng": self.longitude,
            "spot_type": self.spot_type,
            "status": "APPROVED" if self.approved else "PENDING",
            "created_at": self.created_at.isoformat() + "Z" if self.created_at else None
        }
