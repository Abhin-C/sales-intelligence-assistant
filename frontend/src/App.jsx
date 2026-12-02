import { useCallback, useEffect, useState } from "react";
import { getDashboard, getForecast } from "./api";
import UploadCard from "./components/UploadCard.jsx";
import KpiCards from "./components/KpiCards.jsx";
import RevenueChart from "./components/RevenueChart.jsx";
import DataTable from "./components/DataTable.jsx";
import ForecastCard from "./components/ForecastCard.jsx";
import InsightsPanel from "./components/InsightsPanel.jsx";
import { money, num } from "./utils.js";

export default function App() {
  const [dash, setDash] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [version, setVersion] = useState(0); // bumps after data changes to reset AI insights

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [d, f] = await Promise.all([getDashboard(), getForecast()]);
      setDash(d);
      setForecast(f);
      setVersion((v) => v + 1);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const cols = [
    { key: "name", label: "Name" },
    { key: "revenue", label: "Revenue", format: money },
    { key: "orders", label: "Orders", format: num },
    { key: "units", label: "Units", format: num },
    { key: "share_pct", label: "Share", format: (v) => v + "%" },
  ];

  return (
    <div className="container">
      <header>
        <h1>AI Sales Intelligence Assistant</h1>
        <p>Upload sales orders, explore analytics, forecast revenue and get AI recommendations.</p>
      </header>

      <UploadCard onDone={load} />
      {error && <div className="alert error">{error}</div>}
      {loading && <p className="muted">Loading dashboard...</p>}

      {dash && !dash.has_data && !loading && (
        <div className="card empty">No data yet. Upload <code>sample_data/sales_sample.csv</code> to get started.</div>
      )}

      {dash?.has_data && (
        <>
          <KpiCards overview={dash.overview} growth={dash.growth} />
          <div className="grid two">
            <RevenueChart monthly={dash.monthly} forecast={forecast} />
            <ForecastCard forecast={forecast} />
          </div>
          <div className="grid two">
            <DataTable title="Top Customers" rows={dash.top_customers} cols={cols} />
            <DataTable title="Best-Selling Products" rows={dash.top_products} cols={cols} />
          </div>
          <InsightsPanel key={version} />
        </>
      )}
    </div>
  );
}
