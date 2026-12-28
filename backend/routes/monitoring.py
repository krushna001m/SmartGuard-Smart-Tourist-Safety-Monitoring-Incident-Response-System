from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user

from backend.models.db_schema import db, LocationLog

# =========================
# EXISTING SERVICES (DO NOT TOUCH)
# =========================
from backend.services.danger_zone_service import (
    assess_area_risk,
    get_danger_zones_around,
    check_user_in_danger_zone,
    haversine_distance,
    get_approved_service_zones 
)

# =========================
# AI RISK ENGINE (EXISTING)
# =========================
from ai_core.context_aware_engine import calculate_risk

# =========================
# 🔥 CONTENT-BASED AI IMPORTS
# =========================
from backend.models.preference_model import TouristPreference
from backend.models.service_profile_model import ServiceProfile
from backend.models.service_models import Service, ServiceLocation
from ai_core.content_based_filtering import score_service


monitoring_bp = Blueprint('monitoring', __name__)

# =========================
# PAGES
# =========================
@monitoring_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('tourist/main_module.html')


@monitoring_bp.route('/map')
@login_required
def map_view():
    return render_template('tourist/map_view.html')

@monitoring_bp.route("/api/tourist/danger-zones", methods=["GET"])
@login_required
def get_all_danger_zones():

    # OSM hazards (live)
    osm_zones = get_danger_zones_around(0, 0)  # we ignore coords here

    # Service/admin approved hazards
    service_zones = get_approved_service_zones()

    return jsonify(osm_zones + service_zones)

# =========================
# LOCATION UPDATE API
# =========================
@monitoring_bp.route('/api/update_location', methods=['POST'])
def update_location():

    if not current_user.is_authenticated:
        return jsonify({"error": "unauthorized"}), 401

    data = request.get_json(silent=True)
    if not data:
        return jsonify({
            'status': 'error',
            'message': 'Missing JSON payload'
        }), 400

    lat = data.get('lat')
    lng = data.get('lng')

    try:
        lat_float = float(lat)
        lng_float = float(lng)

        # =========================
        # 1️⃣ RULE-BASED RISK (EXISTING)
        # =========================
        rule_risk = assess_area_risk(lat_float, lng_float)

        # =========================
        # 2️⃣ AI INPUT PREPARATION
        # =========================
        zones = get_danger_zones_around(lat_float, lng_float)

        # Distance to nearest danger zone (meters)
        distance = zones[0]["distance"] if zones else 3000

        # Mock crowd density (future real-time source)
        crowd_density = 0.6

        # Medical risk flag (safe default)
        medical_flag = False

        # =========================
        # 3️⃣ CONTEXT-AWARE AI RISK
        # =========================
        ai_level, ai_score = calculate_risk(
            distance=distance,
            crowd=crowd_density,
            medical=medical_flag
        )

        # =========================
        # 4️⃣ CONTENT-BASED AI RECOMMENDATIONS
        # =========================
        ai_suggestions = []

        tourist_pref = TouristPreference.query.filter_by(
            tourist_id=current_user.id
        ).first()

        if tourist_pref:

            # Pull profile + service + location in one query so we can display
            # the actual nearby service name in AI suggestions.
            service_profiles = (
                db.session.query(ServiceProfile, Service, ServiceLocation)
                .join(Service, Service.id == ServiceProfile.service_id)
                .join(ServiceLocation, ServiceLocation.service_id == Service.id)
                .filter(Service.approved == 1)
                .all()
            )

            scored_services = []

            for sp, service, loc in service_profiles:

                # Distance tourist → service
                service_distance = haversine_distance(
                    lat_float, lng_float,
                    loc.latitude, loc.longitude
                )

                # Adapter object for scoring engine
                service_data = {
                    "rating": 3,  # default (can be learned later)
                    "type": sp.activity_type
                }

                score = score_service(
                    service_data,
                    rule_risk["risk"],
                    service_distance
                )

                if score >= 0.4:  # relevance threshold
                    scored_services.append((service, sp, score))

            # Sort by relevance
            scored_services.sort(key=lambda x: x[2], reverse=True)

            # Top 3 suggestions
            seen_service_ids = set()
            for service, sp, score in scored_services[:3]:
                if service.id in seen_service_ids:
                    continue
                seen_service_ids.add(service.id)

                # Show the real nearby service name (what users expect)
                service_name = service.service_name

                ai_suggestions.append(
                    f"{service_name} ({round(score * 100)}% relevance)"
                )

    except (TypeError, ValueError) as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

    # =========================
    # 5️⃣ SAVE LOCATION LOG (UNCHANGED)
    # =========================
    log = LocationLog(
        user_id=current_user.id,
        latitude=lat_float,
        longitude=lng_float,
        is_safe=rule_risk["safe"]
    )

    db.session.add(log)
    db.session.commit()

    # =========================
    # 6️⃣ MERGED RESPONSE (SAFE + AI)
    # =========================
    return jsonify({
        # 🔒 Existing frontend fields
        'status': 'success',
        'safe': rule_risk["safe"],
        'risk': rule_risk["risk"],
        'message': rule_risk["message"],
        # Backward compatible (legacy UI)
        'suggestions': rule_risk["suggestions"] + ai_suggestions,

        # Preferred split fields (new UI)
        'safety_suggestions': rule_risk["suggestions"],
        'suggested_services': ai_suggestions,

        # 🧠 AI metadata (non-breaking)
        'ai_risk_level': ai_level,
        'ai_risk_score': round(ai_score, 2)
    })
