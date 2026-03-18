from datetime import datetime

# Rule engine flags transactions based on business logic
# This mimics how real banks layer rules on top of ML models

def get_risk_score(anomaly_score):
    """
    Convert Isolation Forest anomaly score to 0-100 risk score.
    IsolationForest score_samples() returns negative values:
    more negative = more anomalous = higher fraud risk
    """
    # Typical range is roughly -0.7 to 0.1
    # We map this to 0-100
    normalized = max(0, min(1, (-anomaly_score - 0.1) / 0.6))
    return round(normalized * 100, 1)


def apply_rules(transaction: dict) -> list:
    """
    Apply business rules to a transaction.
    Returns list of triggered rule names.
    """
    triggered = []

    amount = transaction.get("Amount", 0)
    hour = transaction.get("Hour", 12)  # 0-23

    # Rule 1: Large transaction
    if amount > 1000:
        triggered.append("LARGE_TRANSACTION")

    # Rule 2: Very large transaction
    if amount > 5000:
        triggered.append("VERY_LARGE_TRANSACTION")

    # Rule 3: Late night transaction (11pm - 5am)
    if hour >= 23 or hour <= 5:
        triggered.append("LATE_NIGHT_TRANSACTION")

    # Rule 4: Large amount late at night
    if amount > 500 and (hour >= 23 or hour <= 5):
        triggered.append("HIGH_RISK_NIGHT_TRANSACTION")

    # Rule 5: Micro transaction (potential card testing)
    if 0 < amount < 1:
        triggered.append("MICRO_TRANSACTION_CARD_TEST")

    return triggered


def get_alert_level(risk_score: float, rules_triggered: list) -> str:
    """
    Determine overall alert level based on risk score + rules.
    """
    high_risk_rules = {"VERY_LARGE_TRANSACTION", "HIGH_RISK_NIGHT_TRANSACTION", "MICRO_TRANSACTION_CARD_TEST"}

    if risk_score >= 75 or any(r in high_risk_rules for r in rules_triggered):
        return "HIGH"
    elif risk_score >= 45 or len(rules_triggered) >= 2:
        return "MEDIUM"
    elif risk_score >= 20 or len(rules_triggered) >= 1:
        return "LOW"
    else:
        return "SAFE"


def analyze_transaction(transaction: dict, anomaly_score: float) -> dict:
    """
    Full analysis of a transaction combining ML score + rules.
    Returns enriched transaction with risk info.
    """
    risk_score = get_risk_score(anomaly_score)
    rules_triggered = apply_rules(transaction)
    alert_level = get_alert_level(risk_score, rules_triggered)

    return {
        "risk_score": risk_score,
        "rules_triggered": rules_triggered,
        "alert_level": alert_level,
        "is_fraud_predicted": risk_score >= 60 or alert_level == "HIGH"
    }
