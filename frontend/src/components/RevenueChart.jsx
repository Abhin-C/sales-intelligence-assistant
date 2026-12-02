import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { money } from "../utils.js";

export default function RevenueChart({ monthly, forecast }) {
  const data = monthly.map((m) => ({ month: m.month, revenue: m.revenue }));
  if (forecast?.available && data.length) {
    data[data.length - 1].forecast = data[data.length - 1].revenue; // connect the dashed line
    data.push({ month: forecast.next_month, forecast: forecast.predicted_revenue });
  }
  return (
    <div className="card">
      <h3>Monthly Revenue</h3>
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={data} margin={{ top: 10, right: 20, left: 10, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="month" />
          <YAxis tickFormatter={(v) => (v / 1000).toFixed(0) + "k"} />
          <Tooltip formatter={(v) => money(v)} />
          <Legend />
          <Line type="monotone" dataKey="revenue" name="Actual" stroke="#4f46e5" strokeWidth={2} />
          <Line type="monotone" dataKey="forecast" name="Forecast" stroke="#f59e0b" strokeWidth={2} strokeDasharray="6 4" />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
