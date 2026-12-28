from backend.models.db_schema import db
from datetime import datetime

class ReportedDangerZone(db.Model):
    __tablename__ = "reported_danger_zones"

    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.Integer, nullable=False)

    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    radius = db.Column(db.Integer, nullable=False)
    risk_type = db.Column(db.String(50), nullable=False)

    approved = db.Column(db.Boolean, default=False)
    rejected = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    until = db.Column(db.DateTime, nullable=True)
    visibility = db.Column(db.Boolean, default=True)

    def is_currently_visible(self):
        """Check if the danger zone is currently visible based on time constraints"""
        # If visibility is explicitly False, always hide
        if self.visibility is False:
            return False
        
        # Check time constraints (NULL or True visibility both mean visible if not expired)
        if self.until is not None:
            # Always compare using UTC time
            current_time = datetime.utcnow()
            is_expired = current_time > self.until
            
            # Auto-update visibility to False if zone has expired
            if is_expired and self.visibility is not False:
                try:
                    self.visibility = False
                    db.session.add(self)
                    db.session.commit()
                    print(f"🔴 Zone {self.id} expired - visibility updated to False in DB")
                except Exception as e:
                    print(f"⚠️ Failed to update zone {self.id} visibility: {str(e)}")
                    db.session.rollback()
                return False
            
            return current_time <= self.until
        
        return True

    def to_dict(self):
        # Determine status based on rejection and approval
        if self.rejected:
            status = "REJECTED"
        elif self.approved:
            status = "APPROVED"
        else:
            status = "PENDING"
        
        return {
            "id": self.id,
            "service_id": self.service_id,
            "lat": self.latitude,
            "lng": self.longitude,
            "radius": self.radius,
            "risk_type": self.risk_type,
            "status": status,
            "created_at": self.created_at.isoformat() + "Z" if self.created_at else None,
            "until": (self.until.isoformat() + "Z") if self.until else None,
            "visibility": self.visibility,
            "is_visible": self.is_currently_visible()
        }

