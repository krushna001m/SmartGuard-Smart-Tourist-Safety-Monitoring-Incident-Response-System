from flask import Blueprint, jsonify
from flask_login import current_user
from backend.models.db_schema import db
from backend.models.service_models import Service, ServiceLocation
from backend.models.reported_tourist_spot import ReportedTouristSpot
# =========================
# TOURIST SERVICES BLUEPRINT
# =========================
tourist_services_bp = Blueprint(
    "tourist_services",
    __name__,
    url_prefix="/api/tourist"
)


# =========================
# API: GET APPROVED SERVICES WITH LOCATION
# =========================
@tourist_services_bp.route("/services", methods=["GET"])
def get_services_for_tourist():
    """
    Returns all APPROVED services that have a saved location.
    Used by Tourist Map to display service markers.
    """

    # 🔐 API-safe auth check (NO redirects)
    if not current_user.is_authenticated:
        return jsonify({"error": "unauthorized"}), 401

    services = (
        db.session.query(Service, ServiceLocation)
        .join(ServiceLocation, Service.id == ServiceLocation.service_id)
        .filter(Service.approved.is_(True))
        .all()
    )

    response = []

    for service, location in services:
        # Safety guard (in case of bad data)
        if location.latitude is None or location.longitude is None:
            continue

        response.append({
            "id": service.id,
            "name": service.service_name,
            "type": service.service_type,
            "category": service.service_category,
            "emergency_type": service.emergency_type,
            "latitude": float(location.latitude),
            "longitude": float(location.longitude),
            "opening_time": service.opening_time.strftime("%H:%M") if service.opening_time else "09:00",
            "closing_time": service.closing_time.strftime("%H:%M") if service.closing_time else "21:00"
        })

    return jsonify(response), 200

@tourist_services_bp.route("/spots", methods=["GET"])
def get_tourist_spots_for_tourist():
    """
    Returns all APPROVED tourist spots reported by services.
    Used by Tourist Map to display tourist spot markers.
    """

    # 🔐 API-safe auth check (NO redirects)
    if not current_user.is_authenticated:
        return jsonify({"error": "unauthorized"}), 401

    spots = (
        db.session.query(ReportedTouristSpot, Service)
        .join(Service, ReportedTouristSpot.service_id == Service.id)
        .filter(ReportedTouristSpot.approved.is_(True))
        .all()
    )

    response = []

    for spot, service in spots:
        response.append({
            "id": spot.id,
            "name": spot.name,
            "spot_type": spot.spot_type,
            "description": spot.description,
            "latitude": float(spot.latitude),
            "longitude": float(spot.longitude),
            "requested_by": service.service_name
        })

    return jsonify(response), 200