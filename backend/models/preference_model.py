from backend.models.db_schema import db

class TouristPreference(db.Model):
    __tablename__ = "tourist_preferences"

    id = db.Column(db.Integer, primary_key=True)

    tourist_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),   # ✅ FIXED
        nullable=False,
        unique=True
    )

    activity_type = db.Column(db.String(50))
    food_preference = db.Column(db.String(50))
    crowd_tolerance = db.Column(db.Integer)
    budget_level = db.Column(db.Integer)
    mobility_level = db.Column(db.String(20))

    created_at = db.Column(db.DateTime, default=db.func.now())
    updated_at = db.Column(
        db.DateTime,
        default=db.func.now(),
        onupdate=db.func.now()
    )

    def __repr__(self):
        return f"<TouristPreference user={self.tourist_id}>"
