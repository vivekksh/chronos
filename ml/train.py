import pandas as pd
import xgboost as xgb
import joblib

# Load data
df = pd.read_csv("data/sales.csv")

# Features
X = df[[
    "temperature",
    "rain",
    "humidity",
    "day_of_week",
    "event_flag",
    "historical_sales"
]]

# Target
y = df["sales"]

# Train model
model = xgb.XGBRegressor(
    n_estimators=100,
    max_depth=4,
    learning_rate=0.1
)

model.fit(X, y)

# Save model
joblib.dump(model, "ml/model.pkl")

print("Model trained and saved!")