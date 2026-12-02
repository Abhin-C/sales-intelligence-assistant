import { useRef, useState } from "react";
import { clearData, uploadCsv } from "../api";

export default function UploadCard({ onDone }) {
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState(null);
  const input = useRef(null);

  async function submit() {
    if (!file) return;
    setBusy(true);
    setMsg(null);
    try {
      const r = await uploadCsv(file);
      setMsg({ ok: true, text: r.message });
      setFile(null);
      if (input.current) input.current.value = "";
      onDone();
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy(false);
    }
  }

  async function reset() {
    if (!window.confirm("Delete all uploaded sales data?")) return;
    try {
      await clearData();
      setMsg({ ok: true, text: "All data deleted." });
      onDone();
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    }
  }

  return (
    <div className="card upload">
      <div>
        <h3>Upload Sales Data</h3>
        <p className="muted">
          CSV columns: order_id, order_date, customer_name, product_name, quantity, unit_price (category optional)
        </p>
      </div>
      <div className="actions">
        <input ref={input} type="file" accept=".csv" onChange={(e) => setFile(e.target.files[0] || null)} />
        <button onClick={submit} disabled={!file || busy}>{busy ? "Uploading..." : "Upload"}</button>
        <button className="secondary" onClick={reset}>Clear data</button>
      </div>
      {msg && <div className={"alert " + (msg.ok ? "ok" : "error")}>{msg.text}</div>}
    </div>
  );
}
