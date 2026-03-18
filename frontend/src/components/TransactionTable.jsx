export default function TransactionTable({ transactions }) {
  const getRiskColor = (level) => {
    const colors = { HIGH: "#e53e3e", MEDIUM: "#dd6b20", LOW: "#d69e2e", SAFE: "#38a169" };
    return colors[level] || "#718096";
  };

  return (
    <div className="table-container">
      <h2>Recent Transactions</h2>
      {transactions.length === 0 ? (
        <p className="empty">No transactions yet. Click "Simulate Transactions" to get started!</p>
      ) : (
        <table className="tx-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Amount</th>
              <th>Hour</th>
              <th>Risk Score</th>
              <th>Alert Level</th>
              <th>Fraud Predicted</th>
              <th>Rules Triggered</th>
              <th>Time</th>
            </tr>
          </thead>
          <tbody>
            {transactions.map(tx => (
              <tr key={tx.id} className={tx.is_fraud_predicted ? "fraud-row" : ""}>
                <td>#{tx.id}</td>
                <td>${Number(tx.amount).toFixed(2)}</td>
                <td>{tx.hour}:00</td>
                <td>
                  <div className="risk-bar-container">
                    <div
                      className="risk-bar"
                      style={{
                        width: `${tx.risk_score}%`,
                        backgroundColor: getRiskColor(tx.alert_level)
                      }}
                    />
                    <span>{tx.risk_score}</span>
                  </div>
                </td>
                <td>
                  <span className="badge" style={{ backgroundColor: getRiskColor(tx.alert_level) }}>
                    {tx.alert_level}
                  </span>
                </td>
                <td>{tx.is_fraud_predicted ? "🚨 Yes" : "✅ No"}</td>
                <td className="rules-cell">
                  {JSON.parse(tx.rules_triggered || "[]").map(rule => (
                    <span key={rule} className="rule-mini">{rule.replace(/_/g, " ")}</span>
                  ))}
                </td>
                <td className="time-cell">{new Date(tx.created_at).toLocaleTimeString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
