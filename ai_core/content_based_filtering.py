def score_service(service, risk_level, distance):
    safety_weight = {"LOW": 1.0, "MEDIUM": 0.6, "HIGH": 0.3}

    score = (
        safety_weight.get(risk_level, 0.6) * 0.5 +
        (1 / (distance + 1)) * 0.3 +
        service.get("rating", 3) * 0.2
    )

    # Keep downstream UI percentages sane (0–100%)
    return max(0.0, min(float(score), 1.0))

def rank_services(services, risk_level):
    scored = []
    for s in services:
        score = score_service(s, risk_level, s["distance"])
        scored.append({**s, "score": round(score, 2)})

    return sorted(scored, key=lambda x: x["score"], reverse=True)
