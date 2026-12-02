import { money, num } from "../utils.js";

export default function KpiCards({ overview, growth }) {
  const g = growth?.growth_pct;
  const gText = g == null ? "N/A" : (g >= 0 ? "+" : "") + g + "%";
  const cards = [
    { label: "Total Revenue", value: money(overview.total_revenue) },
    { label: "Total Orders", value: num(overview.total_orders) },
    { label: "Customers", value: num(overview.unique_customers) },
    { label: "Avg Order Value", value: money(overview.avg_order_value) },
    {
      label: `Growth (${growth.previous_month || "-"} to ${growth.current_month || "-"})`,
      value: gText,
      cls: g == null ? "" : g >= 0 ? "up" : "down",
    },
  ];
  return (
    <div className="grid kpis">
      {cards.map((c) => (
        <div className="card kpi" key={c.label}>
          <span className="muted">{c.label}</span>
          <strong className={c.cls}>{c.value}</strong>
        </div>
      ))}
    </div>
  );
}
