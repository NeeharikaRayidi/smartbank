import sqlite3
import json
from datetime import datetime

DB_PATH = "smartbank.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Returns dict-like rows
    return conn

def init_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            hour INTEGER,
            risk_score REAL,
            alert_level TEXT,
            is_fraud_predicted INTEGER,
            rules_triggered TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id INTEGER,
            alert_level TEXT,
            rules_triggered TEXT,
            risk_score REAL,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (transaction_id) REFERENCES transactions(id)
        )
    """)

    conn.commit()
    conn.close()
    print("Database initialized.")

def save_transaction(transaction: dict, analysis: dict) -> int:
    """Save a transaction and its analysis to DB. Returns transaction ID."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transactions (amount, hour, risk_score, alert_level, is_fraud_predicted, rules_triggered)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        transaction.get("Amount"),
        transaction.get("Hour", 12),
        analysis["risk_score"],
        analysis["alert_level"],
        1 if analysis["is_fraud_predicted"] else 0,
        json.dumps(analysis["rules_triggered"])
    ))

    transaction_id = cursor.lastrowid

    # Save alert if not SAFE
    if analysis["alert_level"] != "SAFE":
        cursor.execute("""
            INSERT INTO alerts (transaction_id, alert_level, rules_triggered, risk_score)
            VALUES (?, ?, ?, ?)
        """, (
            transaction_id,
            analysis["alert_level"],
            json.dumps(analysis["rules_triggered"]),
            analysis["risk_score"]
        ))

    conn.commit()
    conn.close()
    return transaction_id

def get_recent_transactions(limit=50) -> list:
    """Fetch recent transactions."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM transactions ORDER BY created_at DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_stats() -> dict:
    """Get summary statistics for dashboard."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as total FROM transactions")
    total = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as flagged FROM transactions WHERE is_fraud_predicted = 1")
    flagged = cursor.fetchone()["flagged"]

    cursor.execute("SELECT AVG(amount) as avg_amount FROM transactions")
    avg_amount = cursor.fetchone()["avg_amount"] or 0

    cursor.execute("SELECT AVG(risk_score) as avg_risk FROM transactions")
    avg_risk = cursor.fetchone()["avg_risk"] or 0

    cursor.execute("""
        SELECT alert_level, COUNT(*) as count
        FROM transactions
        GROUP BY alert_level
    """)
    alert_breakdown = {row["alert_level"]: row["count"] for row in cursor.fetchall()}

    conn.close()

    return {
        "total_transactions": total,
        "flagged_transactions": flagged,
        "avg_transaction_amount": round(avg_amount, 2),
        "avg_risk_score": round(avg_risk, 2),
        "alert_breakdown": alert_breakdown
    }

def get_recent_alerts(limit=10) -> list:
    """Fetch recent high/medium alerts."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.*, t.amount, t.hour
        FROM alerts a
        JOIN transactions t ON a.transaction_id = t.id
        ORDER BY a.created_at DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
