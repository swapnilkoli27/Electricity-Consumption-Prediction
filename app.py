from flask import Flask, jsonify, request, render_template
import os
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler

app = Flask(__name__)

CSV_PATH = "projects/electricity/electricity_consumption_data.csv"

def generate_electricity_csv():
    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    random.seed(42)
    
    data = []
    start_date = datetime(2025, 1, 1)
    
    for i in range(365):
        current_date = start_date + timedelta(days=i)
        month = current_date.month
        
        if month in [6, 7, 8]:
            temp = round(random.uniform(27.0, 37.0), 1)
        elif month in [11, 12, 1, 2]:
            temp = round(random.uniform(6.0, 16.0), 1)
        else:
            temp = round(random.uniform(16.0, 26.0), 1)
            
        humidity = round(random.uniform(35.0, 80.0), 1)
        day_of_week = current_date.strftime("%A")
        is_holiday = 1 if day_of_week in ["Saturday", "Sunday"] or random.random() < 0.05 else 0
        occupants = random.randint(1, 5)
        
        base_load = 10.0
        temp_factor = ((temp - 21.0) ** 2) * 0.18
        humidity_factor = humidity * 0.06
        occupants_factor = occupants * 4.2
        holiday_factor = is_holiday * 3.0
        noise = random.uniform(-2.0, 2.0)
        
        consumption = round(base_load + temp_factor + humidity_factor + occupants_factor + holiday_factor + noise, 2)
        
        data.append({
            "Date": current_date.strftime("%Y-%m-%d"),
            "Temperature": temp,
            "Humidity": humidity,
            "Day_Of_Week": day_of_week,
            "Is_Holiday": is_holiday,
            "Number_Of_Occupants": occupants,
            "Consumption_kWh": consumption
        })
        
    df = pd.DataFrame(data)
    df.to_csv(CSV_PATH, index=False)

if not os.path.exists(CSV_PATH):
    generate_electricity_csv()

df_data = pd.read_csv(CSV_PATH)
X_train = df_data[["Temperature", "Humidity", "Is_Holiday", "Number_Of_Occupants"]].values
y_train = df_data["Consumption_kWh"].values

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_train)

model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_scaled, y_train)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/history")
def get_history():
    df = pd.read_csv(CSV_PATH)
    return jsonify(df.to_dict(orient="records"))

@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.json
    try:
        temp = float(data["temperature"])
        humidity = float(data["humidity"])
        is_holiday = int(data["is_holiday"])
        occupants = int(data["number_of_occupants"])
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Invalid features"}), 400
        
    features = np.array([[temp, humidity, is_holiday, occupants]])
    features_scaled = scaler.transform(features)
    
    kwh = float(model.predict(features_scaled)[0])
    cost = round(kwh * 0.15, 2)
    
    recommendations = []
    if temp > 28 and kwh > 28:
        recommendations.append("High cooling demand. Setting thermostat to 25°C reduces consumption by up to 10%.")
    if temp < 13 and kwh > 28:
        recommendations.append("High heating demand. Insulate windows and doors to prevent heat loss.")
    if occupants > 3 and kwh > 25:
        recommendations.append("High household activity. Leverage off-peak hours for washing and high-load appliances.")
    if humidity > 70:
        recommendations.append("High humidity levels detected. Run dehumidifiers to increase perceived comfort.")
        
    if not recommendations:
        recommendations.append("Energy consumption within eco-friendly limits. Maintain current settings.")
        
    return jsonify({
        "consumption_kwh": round(kwh, 2),
        "cost_est": cost,
        "recommendations": recommendations
    })

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5003)
