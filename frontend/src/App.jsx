import { useState, useEffect } from "react";
import Dashboard from "./components/Dashboard";
import TransactionTable from "./components/TransactionTable";
import RiskChart from "./components/RiskChart";
import "./App.css";

const API = "http://localhost:5000/api";

export default function App() {
  const [stats, setStats] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState("dashboard");

  const fetchData = async () => {
    try {
      const [statsRes, txRes, alertRes] = await Promise.all([
        fetch(`${API}/stats`),
        fetch(`${API}/transactions?limit=50`),
        fetch(`${API}/alerts?limit=10`)
      ]);
      setStats(await statsRes.json());
      setTransactions(await txRes.json());
      setAlerts(await alertRes.json());
    } catch (err) {
      console.error("API error:", err);
    }
  };

  const simulateTransactions = async () => {
    setLoading(true);
    try {
      await fetch(`${API}/simulate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ count: 20 })
      });
      await fetchData();
    } catch (err) {
      console.error("Simulate error:", err);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 10000); // Refresh every 10s
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app">
      <header className="header">
        <div className="header-left">
          <span className="logo">🏦</span>
          <h1>SmartBank</h1>
          <span className="subtitle">Fraud Detection Platform</span>
        </div>
        <button className="simulate-btn" onClick={simulateTransactions} disabled={loading}>
          {loading ? "Simulating..." : "⚡ Simulate Transactions"}
        </button>
      </header>

      <nav className="tabs">
        {["dashboard", "transactions", "alerts"].map(tab => (
          <button
            key={tab}
            className={`tab ${activeTab === tab ? "active" : ""}`}
            onClick={() => setActiveTab(tab)}
          >
            {tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </nav>

      <main className="main">
        {activeTab === "dashboard" && (
          <>
            <Dashboard stats={stats} />
            <RiskChart transactions={transactions} />
          </>
        )}
        {activeTab === "transactions" && (
          <TransactionTable transactions={transactions} />
        )}
        {activeTab === "alerts" && (
          <div className="alerts-panel">
            <h2>Recent Alerts</h2>
            {alerts.length === 0 ? (
              <p className="empty">No alerts yet. Simulate some transactions!</p>
            ) : (
              alerts.map(alert => (
                <div key={alert.id} className={`alert-card alert-${alert.alert_level.toLowerCase()}`}>
                  <div className="alert-header">
                    <span className="alert-badge">{alert.alert_level}</span>
                    <span className="alert-amount">${alert.amount?.toFixed(2)}</span>
                    <span className="alert-score">Risk: {alert.risk_score}</span>
                  </div>
                  <div className="alert-rules">
                    {JSON.parse(alert.rules_triggered || "[]").map(rule => (
                      <span key={rule} className="rule-tag">{rule.replace(/_/g, " ")}</span>
                    ))}
                  </div>
                  <div className="alert-time">{new Date(alert.created_at).toLocaleString()}</div>
                </div>
              ))
            )}
          </div>
        )}
      </main>
    </div>
  );
}
