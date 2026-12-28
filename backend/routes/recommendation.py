from flask import Blueprint, jsonify

recommendation_bp = Blueprint('recommendation', __name__)

@recommendation_bp.route('/api/recommendations')
def get_recommendations():
    # NOTE: In the full implementation, this calls ai_core/context_aware_engine.py
    # For now, we return mock data compatible with the frontend
    
    mock_data = [
        {"name": "Central Museum", "type": "History", "score": "95%"},
        {"name": "Safe Haven Cafe", "type": "Food", "score": "90%"},
        {"name": "Riverside Park", "type": "Nature", "score": "85%"}
    ]
    return jsonify(mock_data)