import math
from datetime import datetime
from backend.models.db_schema import DangerZone

# =====================================================
# Utility: Haversine Distance (KM)
# =====================================================
def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371.0  # Earth radius in KM

    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2) ** 2 + \
        math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


# =====================================================
# CORE ENGINE: Area Risk Assessment
# =====================================================
def assess_area_risk(user_lat, user_lng):
    """
    Determines risk level and safety recommendations
    based on user's real-time location.
    """

    # -------------------------------------------------
    # 1️⃣ Check against DYNAMIC Danger Zones (DB)
    # -------------------------------------------------
    danger_zones = DangerZone.query.filter_by(active=True).all()

    for zone in danger_zones:
        distance = haversine_distance(
            user_lat, user_lng,
            zone.latitude, zone.longitude
        )

        if distance <= zone.radius_km:
            return {
                "safe": False,
                "risk": zone.risk_level,
                "message": f"⚠️ {zone.name} detected ({zone.risk_level} risk)",
                "suggestions": get_suggestions(zone.risk_level)
            }

    # -------------------------------------------------
    # 2️⃣ Unknown / Unmonitored Area
    # -------------------------------------------------
    return {
        "safe": True,
        "risk": "LOW",
        "message": "You are in a monitored area",
        "suggestions": get_suggestions("LOW")
    }

# =====================================================
# Backward Compatibility Wrapper
# =====================================================
def check_safe_zone(user_lat, user_lng):
    """
    Legacy wrapper for existing routes.
    Returns (is_safe, message) to avoid breaking older code.
    """
    result = assess_area_risk(user_lat, user_lng)

    return result["safe"], result["message"]

# =====================================================
# Safety Suggestions Engine (Rule-based AI)
# =====================================================
def get_suggestions(risk_level):

    suggestions_map = {
        "HIGH": [
            "Move towards a crowded or well-lit area",
            "Avoid isolated streets or shortcuts",
            "Keep SOS ready",
            "Share live location with a trusted contact"
        ],
        "MEDIUM": [
            "Stay alert and aware of surroundings",
            "Avoid using headphones",
            "Stick to main roads"
        ],
        "LOW": [
            "Stay aware of surroundings",
            "Keep phone charged",
            "Enjoy your visit safely"
        ]
    }

    return suggestions_map.get(risk_level, suggestions_map["LOW"])
