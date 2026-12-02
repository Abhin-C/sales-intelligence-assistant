import numpy as np


def _next_month(month: str) -> str:
    y, m = map(int, month.split("-"))
    y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return f"{y:04d}-{m:02d}"


def forecast_next_month(monthly: list) -> dict:
    """Linear-regression trend on monthly revenue, with a +/- 1 std-error range."""
    if len(monthly) < 3:
        return {"available": False,
                "message": "At least 3 months of data are needed to generate a forecast."}

    y = np.array([m["revenue"] for m in monthly], dtype=float)
    x = np.arange(len(y), dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    fitted = slope * x + intercept

    ss_res = float(np.sum((y - fitted) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot else 0.0
    std_err = (ss_res / max(len(y) - 2, 1)) ** 0.5

    predicted = max(0.0, float(slope * len(y) + intercept))
    return {
        "available": True,
        "method": "Linear regression on monthly revenue",
        "next_month": _next_month(monthly[-1]["month"]),
        "predicted_revenue": round(predicted, 2),
        "lower_bound": round(max(0.0, predicted - std_err), 2),
        "upper_bound": round(predicted + std_err, 2),
        "monthly_trend": round(float(slope), 2),
        "r_squared": round(r2, 3),
        "months_used": len(y),
        "note": "The latest month may be incomplete, which can pull the forecast down.",
    }
