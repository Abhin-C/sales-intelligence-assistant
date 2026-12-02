import { money } from "../utils.js";

export default function ForecastCard({ forecast }) {
  return (
    <div className="card">
      <h3>Next Month Forecast</h3>
      {!forecast?.available ? (
        <p className="muted">{forecast?.message || "Forecast unavailable."}</p>
      ) : (
        <>
          <p className="muted">{forecast.next_month}</p>
          <div className="big">{money(forecast.predicted_revenue)}</div>
          <p>Likely range: {money(forecast.lower_bound)} - {money(forecast.upper_bound)}</p>
          <p className="muted">
            {forecast.method}. Trend {money(forecast.monthly_trend)}/month, R&sup2; {forecast.r_squared},
            based on {forecast.months_used} months.
          </p>
          <p className="muted small">{forecast.note}</p>
        </>
      )}
    </div>
  );
}
