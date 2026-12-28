import os
import joblib
from datetime import datetime

# =========================
# MODEL LOADING (SAFE)
# =========================
# Use a path relative to this file so it works regardless of cwd.
MODEL_PATH = os.path.join(os.path.dirname(__file__), "saved_models", "risk_model.pkl")
model = None


def _load_model():
    """Lazy-load the risk model on first use.

    This avoids import-time side effects (prints and heavy IO) and prevents
    duplicate messages when the Flask debug reloader imports modules twice.
    """
    global model
    try:
        if os.path.exists(MODEL_PATH):
            model = joblib.load(MODEL_PATH)
            print(f"✅ AI risk model loaded from {MODEL_PATH}")
        else:
            print(f"⚠️ AI model not found at {MODEL_PATH}. Using rule-based fallback.")
    except Exception as e:
        print("⚠️ Failed to load AI model:", e)
        model = None


# =====================================================
# CONTEXT FEATURE DERIVATION (BACKEND-ONLY)
# =====================================================
def derive_time_risk():
    """
    Time-based risk:
    Day (0) | Evening (0.5) | Night (1)
    """
    hour = datetime.now().hour

    if hour >= 22 or hour <= 5:
        return 1.0
    elif 18 <= hour < 22:
        return 0.5
    return 0.0


def derive_historical_risk():
    """
    Placeholder for historical incident density.
    Later this can be replaced with:
    - incident count
    - past unsafe logs
    """
    return 0.3


# =====================================================
# CONTEXT-AWARE RISK CALCULATION (PUBLIC API)
# =====================================================
def calculate_risk(
    distance,
    crowd,
    medical,
    time_risk=None,
    historical_risk=None
):
    """
    Hybrid AI + Rule-based risk calculation

    ML FEATURES (5):
    1. distance (meters)
    2. crowd (0–1)
    3. medical (0/1)
    4. time_risk (0–1)
    5. historical_risk (0–1)

    Returns:
        (risk_level, risk_score)
    """

    # =========================
    # AUTO-DERIVE MISSING CONTEXT
    # =========================
    if time_risk is None:
        time_risk = derive_time_risk()

    if historical_risk is None:
        historical_risk = derive_historical_risk()

    # =========================
    # 🧠 ML MODE (PRIMARY)
    # =========================
    # Lazy-load model at first use to avoid import-time side-effects
    if model is None:
        _load_model()

    if model:
        try:
            X = [[
                float(distance),
                float(crowd),
                int(medical),
                float(time_risk),
                float(historical_risk)
            ]]

            score = float(model.predict_proba(X)[0][1])

            level = (
                "HIGH" if score >= 0.7 else
                "MEDIUM" if score >= 0.4 else
                "LOW"
            )

            return level, round(score, 2)

        except Exception as e:
            print("⚠️ AI prediction failed:", e)

    # =========================
    # 🔁 RULE-BASED FALLBACK
    # =========================
    risk_score = 0.0

    # Distance factor
    if distance < 300:
        risk_score += 0.4
    elif distance < 800:
        risk_score += 0.25
    else:
        risk_score += 0.1

    # Crowd factor
    risk_score += crowd * 0.2

    # Medical vulnerability
    if medical:
        risk_score += 0.15

    # Time risk
    risk_score += time_risk * 0.1

    # Historical risk
    risk_score += historical_risk * 0.15

    # Clamp score
    risk_score = min(risk_score, 1.0)

    level = (
        "HIGH" if risk_score >= 0.7 else
        "MEDIUM" if risk_score >= 0.4 else
        "LOW"
    )

    return level, round(risk_score, 2)
