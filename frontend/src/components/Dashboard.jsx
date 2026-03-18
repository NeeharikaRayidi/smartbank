export default function Dashboard({ stats }) {
  if (!stats) return <div className="loading">Loading stats...</div>;

  const cards = [
    { label: "Total Transactions", value: stats.total_transactions, icon: "📊" },
    { label: "Flagged Transactions", value: stats.flagged_transactions, icon: "🚨" },
    { label: "Avg Transaction Amount", value: `$${stats.avg_transaction_amount}`, icon: "💰" },
    { label: "Avg Risk Score", value: `${stats.avg_risk_score}/100`, icon: "⚠️" }
  ];

  return (
    <div className="dashboard">
      <div className="stats-grid">
        {cards.map(card => (
          <div key={card.label} className="stat-card">
            <span className="stat-icon">{card.icon}</span>
            <div className="stat-info">
              <div className="stat-value">{card.value}</div>
              <div className="stat-label">{card.label}</div>
            </div>
          </div>
        ))}
      </div>

      {stats.alert_breakdown && Object.keys(stats.alert_breakdown).length > 0 && (
        <div className="alert-breakdown">
          <h3>Alert Breakdown</h3>
          <div className="breakdown-grid">
            {Object.entries(stats.alert_breakdown).map(([level, count]) => (
              <div key={level} className={`breakdown-item level-${level.toLowerCase()}`}>
                <span className="breakdown-level">{level}</span>
                <span className="breakdown-count">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
