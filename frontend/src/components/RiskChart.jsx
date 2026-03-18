import { useEffect, useRef } from "react";
import { Chart, registerables } from "chart.js";
Chart.register(...registerables);

export default function RiskChart({ transactions }) {
  const barRef = useRef(null);
  const donutRef = useRef(null);
  const barChart = useRef(null);
  const donutChart = useRef(null);

  useEffect(() => {
    if (!transactions.length) return;

    // --- Bar Chart: Risk scores of last 20 transactions ---
    const recent = transactions.slice(0, 20).reverse();
    const labels = recent.map(tx => `#${tx.id}`);
    const scores = recent.map(tx => tx.risk_score);
    const colors = recent.map(tx => {
      const level = tx.alert_level;
      if (level === "HIGH") return "#e53e3e";
      if (level === "MEDIUM") return "#dd6b20";
      if (level === "LOW") return "#d69e2e";
      return "#38a169";
    });

    if (barChart.current) barChart.current.destroy();
    barChart.current = new Chart(barRef.current, {
      type: "bar",
      data: {
        labels,
        datasets: [{
          label: "Risk Score",
          data: scores,
          backgroundColor: colors,
          borderRadius: 4
        }]
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: false },
          title: { display: true, text: "Risk Scores — Last 20 Transactions" }
        },
        scales: {
          y: { min: 0, max: 100, title: { display: true, text: "Risk Score" } },
          x: { title: { display: true, text: "Transaction ID" } }
        }
      }
    });

    // --- Donut Chart: Alert level distribution ---
    const breakdown = {};
    transactions.forEach(tx => {
      breakdown[tx.alert_level] = (breakdown[tx.alert_level] || 0) + 1;
    });

    if (donutChart.current) donutChart.current.destroy();
    donutChart.current = new Chart(donutRef.current, {
      type: "doughnut",
      data: {
        labels: Object.keys(breakdown),
        datasets: [{
          data: Object.values(breakdown),
          backgroundColor: ["#e53e3e", "#dd6b20", "#d69e2e", "#38a169"]
        }]
      },
      options: {
        responsive: true,
        plugins: {
          title: { display: true, text: "Alert Level Distribution" },
          legend: { position: "bottom" }
        }
      }
    });

    return () => {
      if (barChart.current) barChart.current.destroy();
      if (donutChart.current) donutChart.current.destroy();
    };
  }, [transactions]);

  if (!transactions.length) return null;

  return (
    <div className="charts-grid">
      <div className="chart-card">
        <canvas ref={barRef} />
      </div>
      <div className="chart-card">
        <canvas ref={donutRef} />
      </div>
    </div>
  );
}
