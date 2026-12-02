import { useState } from "react";
import { getInsights } from "../api";

export default function InsightsPanel() {
  const [data, setData] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function generate() {
    setBusy(true);
    setError("");
    try {
      setData(await getInsights());
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card">
      <div className="row">
        <h3>AI Business Insights</h3>
        <button onClick={generate} disabled={busy}>{busy ? "Generating..." : "Generate AI Insights"}</button>
      </div>
      {error && <div className="alert error">{error}</div>}
      {data && (
        <>
          <span className="badge">{data.provider}</span>
          {data.note && <div className="alert warn">{data.note}</div>}
          <pre className="insights">{data.summary}</pre>
        </>
      )}
      {!data && !error && <p className="muted">Click the button to get an AI-written summary and recommendations.</p>}
    </div>
  );
}
