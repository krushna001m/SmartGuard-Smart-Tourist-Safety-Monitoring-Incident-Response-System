import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
import joblib

# Dummy training data (synthetic)
data = pd.DataFrame({
    "distance": [50, 100, 500, 1000, 2000],
    "crowd": [0.9, 0.7, 0.5, 0.3, 0.1],
    "medical": [1, 0, 1, 0, 0],
    "risk": [1, 1, 1, 0, 0]
})

X = data[["distance", "crowd", "medical"]]
y = data["risk"]

model = LogisticRegression()
model.fit(X, y)

joblib.dump(model, "ai_core/saved_models/risk_model.pkl")
print("✅ Risk model trained & saved")
