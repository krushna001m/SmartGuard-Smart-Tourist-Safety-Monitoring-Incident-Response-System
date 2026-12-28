import pandas as pd
import numpy as np
from datetime import datetime

def extract_time_features():
    hour = datetime.now().hour
    if hour < 6 or hour > 22:
        return "NIGHT"
    elif 6 <= hour < 12:
        return "MORNING"
    elif 12 <= hour < 18:
        return "AFTERNOON"
    return "EVENING"

def prepare_risk_features(
    distance_to_zone,
    weather,
    crowd_density,
    medical_flag=False
):
    return pd.DataFrame([{
        "distance": distance_to_zone,
        "weather": weather,
        "crowd": crowd_density,
        "time": extract_time_features(),
        "medical": int(medical_flag)
    }])
