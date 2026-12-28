from flask import Blueprint, jsonify, render_template
from flask_login import login_required
from backend.models.db_schema import db, DangerZone
from backend.models.service_models import Service
from backend.models.reported_zone import ReportedDangerZone
from backend.models.reported_tourist_spot import ReportedTouristSpot
from datetime import datetime

# =========================
# ADMIN BLUEPRINT
# =========================
admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)

# =========================
# RISK TYPE → RISK LEVEL MAP
# =========================
RISK_MAP = {
    "HIGH_CRIME": "HIGH",
    "POOR_LIGHTING": "MEDIUM",
    "ISOLATED_AREA": "MEDIUM",
    "CROWD_RISK": "LOW",
    "CONSTRUCTION": "MEDIUM"
}

# =========================
# GPS BUFFER (KM) BY RISK
# =========================
RADIUS_BUFFER = {
    "HIGH": 0.5,
    "MEDIUM": 0.3,
    "LOW": 0.2
}

# =========================
# ADMIN DASHBOARD
# =========================
@admin_bp.route("/dashboard")
@login_required
def admin_dashboard():

    total_services = Service.query.filter_by(approved=1).count()

    pending_services = Service.query.filter_by(approved=0).count()
    rejected_services = Service.query.filter_by(approved=2).count()

    pending_zones = ReportedDangerZone.query.filter_by(approved=False, rejected=False).count()
    pending_spots = ReportedTouristSpot.query.filter_by(approved=False).count()
    active_danger_zones = DangerZone.query.filter_by(active=True).count()

    return render_template(
        "admin/dashboard.html",
        total_services=total_services,
        pending_services=pending_services,
        rejected_services=rejected_services,
        pending_zones=pending_zones,
        pending_spots=pending_spots,
        active_danger_zones=active_danger_zones
    )

from backend.models.sos_alert_model import SOSAlert
from backend.models.db_schema import User   # import user model
from flask_login import login_required

admin_alert_bp = Blueprint("admin_alert", __name__, url_prefix="/admin")

@admin_alert_bp.route("/api/alerts", methods=["GET"])
@login_required
def get_all_alerts():
    alerts = SOSAlert.query.order_by(SOSAlert.created_at.desc()).all()

    result = []

    for a in alerts:
        user = User.query.get(a.tourist_id)

        result.append({
            "id": a.id,
            "name": user.name if user else "Unknown",
            "mobile": user.mobile if user else "N/A",
            "emergency_contact": user.emergency_contact if user else "N/A",
            "emergency_type": a.emergency_type,   # 🔥 NEW
            "lat": a.latitude,
            "lng": a.longitude,
            "time": a.created_at.strftime("%d %b %Y, %H:%M"),
            "status": a.status
        })

    return jsonify(result)
from flask import Blueprint, jsonify, render_template,request
import re

@admin_alert_bp.route("/api/alerts/<int:aid>", methods=["POST"])
@login_required
def update_alert_status(aid):
    data = request.get_json()
    new_status = data.get("status")

    alert = SOSAlert.query.get_or_404(aid)
    alert.status = new_status
    db.session.commit()

    return jsonify({"status": "updated"})

@admin_bp.route("/alerts")
@login_required
def admin_alerts_page():
    return render_template("admin/alerts.html")




# =========================
# ADMIN PAGES
# =========================
@admin_bp.route("/review-services")
@login_required
def review_services_page():
    return render_template("admin/review_services.html")

@admin_bp.route("/review-danger-zones")
@login_required
def review_danger_zones_page():
    return render_template("admin/review_danger_zones.html")

@admin_bp.route("/review-tourist-spots")
@login_required
def review_tourist_spots_page():
    return render_template("admin/review_tourist_spots.html")

@admin_bp.route("/view-danger-zones")
@login_required
def view_danger_zones_page():
    return render_template("admin/view_danger_zones.html")

# =========================
# API: GET SERVICES
# =========================
@admin_bp.route("/api/services")
@login_required
def get_services():

    services = Service.query.all()

    return jsonify([
        {
            "id": s.id,
            "name": s.service_name,
            "type": s.emergency_type if s.service_category == 'EMERGENCY' else s.service_type,
            "approved": s.approved  # 0 / 1 / 2
        }
        for s in services
    ])
# =========================
# API: GET APPROVED SERVICES ONLY
# =========================
@admin_bp.route("/api/services/approved")
@login_required
def get_approved_services():
    services = Service.query.filter(Service.approved == 1).all()

    return jsonify([
        {
            "id": s.id,
            "name": s.service_name,
            "type": s.emergency_type if s.service_category == 'EMERGENCY' else s.service_type,
            "approved": s.approved
        }
        for s in services
    ])

@admin_bp.route("/view-services")
@login_required
def view_services_page():
    return render_template("admin/view_services.html")


# =========================
# API: APPROVE SERVICE
# =========================
@admin_bp.route("/api/approve-service/<int:sid>", methods=["POST"])
@login_required
def approve_service(sid):

    service = Service.query.get_or_404(sid)
    service.approved = 1  # ✅ Approved
    db.session.commit()

    return jsonify({"status": "approved"})

# =========================
# API: REJECT SERVICE
# =========================
@admin_bp.route("/api/reject-service/<int:sid>", methods=["POST"])
@login_required
def reject_service(sid):

    service = Service.query.get_or_404(sid)
    service.approved = 2  # ✅ Rejected
    db.session.commit()

    return jsonify({"status": "rejected"})

# =========================
# API: DELETE SERVICE (HARD DELETE)
# =========================
@admin_bp.route("/api/delete-service/<int:sid>", methods=["DELETE"])
@login_required
def delete_service(sid):

    # delete reported zones
    ReportedDangerZone.query.filter_by(service_id=sid).delete()

    # delete approved danger zones
    DangerZone.query.filter(
        DangerZone.reported_zone_id.in_(
            db.session.query(ReportedDangerZone.id)
            .filter_by(service_id=sid)
        )
    ).delete(synchronize_session=False)

    # delete service
    service = Service.query.get_or_404(sid)
    db.session.delete(service)

    db.session.commit()
    return jsonify({"status": "deleted"})

# =========================
# API: GET PENDING ZONES
# =========================
@admin_bp.route("/api/zones")
@login_required
def get_zones():

    zones = (
        db.session.query(ReportedDangerZone, Service)
        .join(Service, ReportedDangerZone.service_id == Service.id)
        .filter(ReportedDangerZone.approved == False)
        .filter(ReportedDangerZone.rejected == False)
        .all()
    )

    return jsonify([
        {
            "id": rz.id,
            "lat": rz.latitude,
            "lng": rz.longitude,
            "radius": rz.radius,
            "risk": rz.risk_type,
            "service_name": s.service_name
        }
        for rz, s in zones
    ])

# =========================
# API: GET APPROVED (ACTIVE) ZONES
# =========================
@admin_bp.route("/api/zones/approved")
@login_required
def get_approved_zones():

    zones = (
        db.session.query(DangerZone, ReportedDangerZone, Service)
        .join(ReportedDangerZone, DangerZone.reported_zone_id == ReportedDangerZone.id)
        .join(Service, ReportedDangerZone.service_id == Service.id)
        .filter(DangerZone.active == True)
        .all()
    )

    return jsonify([
        {
            "id": dz.id,
            "risk": dz.risk_level,
            "radius": int(dz.radius_km * 1000),
            "lat": dz.latitude,
            "lng": dz.longitude,
            "requested_by": service.service_name,
            "last_updated": dz.last_updated.isoformat() + "Z"
        }
        for dz, rz, service in zones
    ])

# =========================
# API: APPROVE ZONE
# =========================
@admin_bp.route("/api/approve-zone/<int:zid>", methods=["POST"])
@login_required
def approve_zone(zid):

    zone = ReportedDangerZone.query.get_or_404(zid)
    zone.approved = True

    risk_level = RISK_MAP.get(zone.risk_type, "MEDIUM")

    base_radius_km = zone.radius / 1000
    effective_radius_km = base_radius_km + RADIUS_BUFFER[risk_level]

    existing = DangerZone.query.filter_by(
        reported_zone_id=zone.id
    ).first()

    if not existing:
        danger_zone = DangerZone(
            name=f"Service Report: {zone.risk_type}",
            latitude=zone.latitude,
            longitude=zone.longitude,
            radius_km=effective_radius_km,
            risk_level=risk_level,
            source="Service Provider",
            reported_zone_id=zone.id,
            active=True,
            last_updated=datetime.utcnow()
        )
        db.session.add(danger_zone)

    db.session.commit()
    return jsonify({"status": "approved"})


# =========================
# API: REJECT ZONE
# =========================
@admin_bp.route("/api/reject-zone/<int:zid>", methods=["POST"])
@login_required
def reject_zone(zid):

    zone = ReportedDangerZone.query.get_or_404(zid)
    zone.rejected = True
    zone.approved = False

    # 🔥 Remove any existing live danger zone
    DangerZone.query.filter_by(
        reported_zone_id=zone.id
    ).delete()

    db.session.commit()
    return jsonify({"status": "rejected"})


# =========================
# API: GET PENDING TOURIST SPOTS
# =========================
@admin_bp.route("/api/spots")
@login_required
def get_pending_spots():

    spots = (
        db.session.query(ReportedTouristSpot, Service)
        .join(Service, ReportedTouristSpot.service_id == Service.id)
        .filter(ReportedTouristSpot.approved == False)
        .all()
    )

    return jsonify([
        {
            "id": rs.id,
            "lat": rs.latitude,
            "lng": rs.longitude,
            "name": rs.name,
            "description": rs.description,
            "spot_type": rs.spot_type,
            "service_name": s.service_name
        }
        for rs, s in spots
    ])


# =========================
# API: APPROVE TOURIST SPOT
# =========================
@admin_bp.route("/api/approve-spot/<int:sid>", methods=["POST"])
@login_required
def approve_spot(sid):

    spot = ReportedTouristSpot.query.get_or_404(sid)
    spot.approved = True

    db.session.commit()
    return jsonify({"status": "approved"})


# =========================
# API: REJECT TOURIST SPOT
# =========================
@admin_bp.route("/api/reject-spot/<int:sid>", methods=["POST"])
@login_required
def reject_spot(sid):

    spot = ReportedTouristSpot.query.get_or_404(sid)
    db.session.delete(spot)
    db.session.commit()

    return jsonify({"status": "rejected"})

