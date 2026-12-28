from backend.models.db_schema import db
from datetime import datetime

class SOSAlert(db.Model):
    __tablename__ = "sos_alerts"

    id = db.Column(db.Integer, primary_key=True)

    tourist_id = db.Column(db.Integer, nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

    emergency_type = db.Column(db.String(50))   # 🔥 NEW

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default="NEW")

    # NEW | ACKNOWLEDGED | RESOLVED

    def __repr__(self):
        return f"<SOSAlert id={self.id} tourist={self.tourist_id} status={self.status}>"
