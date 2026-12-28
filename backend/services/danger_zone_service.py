import requests
import math
from backend.models.reported_zone import ReportedDangerZone
from backend.models.db_schema import db
from datetime import datetime

# =====================================================
# 0️⃣ AUTO-UPDATE EXPIRED ZONES
# =====================================================
def mark_expired_zones_invisible():
    """
    Mark all expired danger zones as invisible in the database.
    This runs proactively to keep DB in sync.
    """
    try:
        current_time = datetime.utcnow()
        
        # Find all zones that have an expiry time in the past but are still marked visible
        expired_zones = ReportedDangerZone.query.filter(
            ReportedDangerZone.until.isnot(None),
            ReportedDangerZone.until < current_time,
            (ReportedDangerZone.visibility == True) | (ReportedDangerZone.visibility.is_(None))
        ).all()
        
        if expired_zones:
            print(f"⏰ Found {len(expired_zones)} expired zone(s) - marking as invisible")
            for zone in expired_zones:
                zone.visibility = False
                print(f"  🔴 Zone {zone.id} ({zone.risk_type}): until={zone.until} → visibility=False")
            
            db.session.commit()
            print(f"✅ Successfully updated {len(expired_zones)} zone(s) in DB")
        
        return len(expired_zones)
    
    except Exception as e:
        print(f"❌ Error updating expired zones: {str(e)}")
        db.session.rollback()
        return 0

# =====================================================
# 1️⃣ FETCH LIVE DANGER ZONES (OPENSTREETMAP)
# =====================================================
def get_danger_zones_around(lat, lng, radius_meters=5000):
    """
    Fetches live danger data from OpenStreetMap via Overpass API.
    """
    overpass_url = "http://overpass-api.de/api/interpreter"

    query = f"""
    [out:json][timeout:25];
    (
      way["danger"="yes"](around:{radius_meters},{lat},{lng});
      way["hazard"="yes"](around:{radius_meters},{lat},{lng});
      way["construction"="yes"](around:{radius_meters},{lat},{lng});
      way["crime"="high"](around:{radius_meters},{lat},{lng});
    );
    out center;
    """

    try:
        response = requests.get(overpass_url, params={"data": query})
        if response.status_code == 200:
            return parse_overpass_data(response.json())
    except Exception as e:
        print("⚠️ OSM fetch error:", e)

    return []


def parse_overpass_data(data):
    zones = []

    for element in data.get("elements", []):
        if "center" in element:
            lat = element["center"]["lat"]
            lng = element["center"]["lon"]
        elif "lat" in element and "lon" in element:
            lat = element["lat"]
            lng = element["lon"]
        else:
            continue

        tags = element.get("tags", {})
        zones.append({
            "name": tags.get("name", "Reported Hazard"),
            "type": tags.get("hazard", tags.get("crime", "GENERAL")),
            "lat": lat,
            "lng": lng,
            "radius": 200,
            "source": "OSM"
        })

    return zones


# =====================================================
# 2️⃣ FETCH APPROVED DANGER ZONES (SERVICE + ADMIN)
# =====================================================
def get_approved_service_zones():
    """
    Fetch approved danger zones reported by services.
    Only returns zones that are currently visible (not expired and visibility=True).
    Excludes rejected zones.
    Auto-updates DB visibility flag for expired zones.
    """
    # ✅ Proactively mark expired zones as invisible
    mark_expired_zones_invisible()
    
    # Get all approved zones where visibility is not explicitly False (NULL = visible)
    # AND exclude rejected zones
    zones = ReportedDangerZone.query.filter_by(approved=True, rejected=False).filter(
        (ReportedDangerZone.visibility == True) | (ReportedDangerZone.visibility.is_(None))
    ).all()

    # Filter zones that are still within their visibility period
    visible_zones = [z for z in zones if z.is_currently_visible()]

    return [{
        "name": "Service Reported Zone",
        "type": z.risk_type,
        "lat": z.latitude,
        "lng": z.longitude,
        "radius": z.radius,
        "source": "SERVICE",
        "until": (z.until.isoformat() + "Z") if z.until else None
    } for z in visible_zones]


# =====================================================
# 3️⃣ UNIFIED DANGER CHECK
# =====================================================
def check_user_in_danger_zone(user_lat, user_lng, danger_zones):
    """
    Checks if user is inside any danger zone.
    """
    for zone in danger_zones:
        dist = haversine_distance(
            user_lat, user_lng,
            zone["lat"], zone["lng"]
        )

        if dist <= zone["radius"]:
            return True, {
                "message": f"⚠️ {zone['name']} detected ({zone['type']})",
                "risk": classify_risk(zone["type"]),
                "suggestions": generate_suggestions(zone["type"]),
                "source": zone["source"]
            }

    return False, None


# =====================================================
# 4️⃣ MASTER RISK ASSESSMENT (USED BY monitoring.py)
# =====================================================
def assess_area_risk(user_lat, user_lng):
    """
    Main intelligence function.
    """
    # 1. Internet-based hazards
    osm_zones = get_danger_zones_around(user_lat, user_lng)

    # 2. Service/admin approved hazards
    service_zones = get_approved_service_zones()

    # 3. Combine all
    all_zones = osm_zones + service_zones

    is_danger, details = check_user_in_danger_zone(
        user_lat, user_lng, all_zones
    )

    if is_danger:
        return {
            "safe": False,
            "risk": details["risk"],
            "message": details["message"],
            "suggestions": details["suggestions"]
        }

    return {
        "safe": True,
        "risk": "LOW",
        "message": "You are in a safe area",
        "suggestions": []
    }


# =====================================================
# 5️⃣ UTILITIES
# =====================================================
def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2 +
        math.cos(phi1) * math.cos(phi2) *
        math.sin(dlambda / 2) ** 2
    )
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def classify_risk(risk_type):
    risk_type = risk_type.lower()

    if any(k in risk_type for k in ["crime", "assault", "robbery"]):
        return "HIGH"
    if any(k in risk_type for k in ["construction", "isolated"]):
        return "MEDIUM"
    return "LOW"


def generate_suggestions(risk_type):
    risk_type = risk_type.lower()

    if "crime" in risk_type:
        return [
            "Stay in well-lit areas",
            "Avoid using your phone openly",
            "Move towards crowded places"
        ]
    if "construction" in risk_type:
        return [
            "Follow safety signs",
            "Avoid restricted areas",
            "Wear protective gear if required"
        ]
    if "isolated" in risk_type:
        return [
            "Avoid staying alone",
            "Share live location",
            "Stick to main roads"
        ]

    return ["Proceed with caution", "Be alert to surroundings"]
