from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import numpy as np
import pandas as pd
import random
from database import init_db, save_transaction, get_recent_transactions, get_stats, get_recent_alerts
from rule_engine import analyze_transaction

app = Flask(__name__)
CORS(app)  # Allow React frontend to call this API

# Load ML model, scaler, and feature list at startup
print("Loading ML model...")
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

with open("scaler.pkl", "rb") as f:
    scaler = pickle.load(f)

with open("features.pkl", "rb") as f:
    feature_cols = pickle.load(f)

print("Model loaded successfully!")

# Initialize database
init_db()


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "message": "SmartBank API running"})


@app.route("/api/predict", methods=["POST"])
def predict():
    """
    Predict fraud risk for a single transaction.
    Body: { "Amount": 250.5, "Hour": 14, ...other V features... }
    """
    data = request.get_json()

    if not data or "Amount" not in data:
        return jsonify({"error": "Amount is required"}), 400

    try:
        # Build feature vector (fill missing V features with 0)
        features = {}
        for col in feature_cols:
            features[col] = data.get(col, 0)
        features["Amount"] = scaler.transform([[data["Amount"]]])[0][0]

        feature_vector = pd.DataFrame([features])[feature_cols]

        # Get anomaly score from model
        anomaly_score = model.score_samples(feature_vector)[0]

        # Run full analysis (ML + rules)
        transaction = {
            "Amount": data["Amount"],
            "Hour": data.get("Hour", 12)
        }
        analysis = analyze_transaction(transaction, anomaly_score)

        # Save to database
        transaction_id = save_transaction(transaction, analysis)

        return jsonify({
            "transaction_id": transaction_id,
            "amount": data["Amount"],
            "hour": data.get("Hour", 12),
            "risk_score": analysis["risk_score"],
            "alert_level": analysis["alert_level"],
            "is_fraud_predicted": analysis["is_fraud_predicted"],
            "rules_triggered": analysis["rules_triggered"],
            "anomaly_score": round(float(anomaly_score), 4)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/simulate", methods=["POST"])
def simulate():
    """
    Simulate a batch of random transactions for demo purposes.
    Body: { "count": 20 }
    """
    count = request.get_json().get("count", 10)
    count = min(count, 50)  # Cap at 50

    results = []
    for _ in range(count):
        # Generate random transaction
        amount = round(random.uniform(1, 8000), 2)
        hour = random.randint(0, 23)

        # Random V features (normally distributed, like the dataset)
        v_features = {f"V{i}": round(random.gauss(0, 1), 4) for i in range(1, 29)}

        transaction_data = {"Amount": amount, "Hour": hour, **v_features}

        # Build feature vector
        features = {}
        for col in feature_cols:
            features[col] = transaction_data.get(col, 0)
        features["Amount"] = scaler.transform([[amount]])[0][0]

        feature_vector = pd.DataFrame([features])[feature_cols]
        anomaly_score = model.score_samples(feature_vector)[0]

        transaction = {"Amount": amount, "Hour": hour}
        analysis = analyze_transaction(transaction, anomaly_score)
        transaction_id = save_transaction(transaction, analysis)

        results.append({
            "transaction_id": transaction_id,
            "amount": amount,
            "hour": hour,
            "risk_score": analysis["risk_score"],
            "alert_level": analysis["alert_level"],
            "is_fraud_predicted": analysis["is_fraud_predicted"],
            "rules_triggered": analysis["rules_triggered"]
        })

    return jsonify({"simulated": len(results), "transactions": results})


@app.route("/api/transactions", methods=["GET"])
def transactions():
    """Get recent transactions."""
    limit = request.args.get("limit", 50, type=int)
    data = get_recent_transactions(limit)
    return jsonify(data)


@app.route("/api/stats", methods=["GET"])
def stats():
    """Get dashboard statistics."""
    return jsonify(get_stats())


@app.route("/api/alerts", methods=["GET"])
def alerts():
    """Get recent alerts."""
    limit = request.args.get("limit", 10, type=int)
    return jsonify(get_recent_alerts(limit))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
