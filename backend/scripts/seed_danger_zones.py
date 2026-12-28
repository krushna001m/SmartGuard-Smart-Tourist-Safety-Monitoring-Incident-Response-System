from backend.app import create_app
from backend.models.db_schema import db, DangerZone

app = create_app()

with app.app_context():

    # Optional: clean existing zones
    db.session.query(DangerZone).delete()

    zones = [
        DangerZone(
            name="Isolated Industrial Zone",
            latitude=18.5155,
            longitude=73.8200,
            radius_km=0.8,
            risk_level="MEDIUM",
            source="Municipal Safety Report"
        ),
        DangerZone(
            name="High Crime Area - Downtown",
            latitude=18.5312,
            longitude=73.8441,
            radius_km=1.0,
            risk_level="HIGH",
            source="Open Crime Dataset"
        )
    ]

    db.session.add_all(zones)
    db.session.commit()

    print("✅ Danger zones seeded successfully")
