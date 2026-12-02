from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from ..models import Customer, Order, Product


def _f(v) -> float:
    return round(float(v or 0), 2)


def overview(db: Session) -> dict:
    rev, orders, units = db.query(
        func.coalesce(func.sum(Order.total_amount), 0),
        func.count(Order.id),
        func.coalesce(func.sum(Order.quantity), 0),
    ).one()
    customers = db.query(func.count(func.distinct(Order.customer_id))).scalar() or 0
    return {
        "total_revenue": _f(rev),
        "total_orders": int(orders),
        "total_units": int(units),
        "unique_customers": int(customers),
        "avg_order_value": _f(rev / orders) if orders else 0,
    }


def _ranked(db: Session, entity, order_by: str, limit: int, total_revenue: float) -> list:
    revenue = func.sum(Order.total_amount).label("revenue")
    units = func.sum(Order.quantity).label("units")
    rows = (db.query(entity.name, revenue, func.count(Order.id).label("orders"), units)
            .join(Order, Order.customer_id == entity.id if entity is Customer else Order.product_id == entity.id)
            .group_by(entity.id, entity.name)
            .order_by(desc(units if order_by == "units" else revenue))
            .limit(limit).all())
    return [{
        "name": r.name, "revenue": _f(r.revenue), "orders": int(r.orders), "units": int(r.units),
        "share_pct": round(float(r.revenue) / total_revenue * 100, 2) if total_revenue else 0,
    } for r in rows]


def monthly_revenue(db: Session) -> list:
    rows = (db.query(Order.order_month, func.sum(Order.total_amount), func.count(Order.id))
            .group_by(Order.order_month).order_by(Order.order_month).all())
    return [{"month": m, "revenue": _f(r), "orders": int(c)} for m, r, c in rows]


def growth(monthly: list) -> dict:
    """Latest month in the data vs the month before it (month-over-month growth)."""
    if not monthly:
        return {"growth_pct": None, "current_revenue": 0, "previous_revenue": 0}
    cur = monthly[-1]
    prev = monthly[-2] if len(monthly) > 1 else None
    pct = None
    if prev and prev["revenue"]:
        pct = round((cur["revenue"] - prev["revenue"]) / prev["revenue"] * 100, 2)
    return {
        "current_month": cur["month"], "current_revenue": cur["revenue"],
        "previous_month": prev["month"] if prev else None,
        "previous_revenue": prev["revenue"] if prev else 0,
        "growth_pct": pct,
    }


def dashboard(db: Session) -> dict:
    if db.query(Order.id).first() is None:
        return {"has_data": False}
    ov = overview(db)
    monthly = monthly_revenue(db)
    total = ov["total_revenue"]
    return {
        "has_data": True,
        "overview": ov,
        "growth": growth(monthly),
        "top_customers": _ranked(db, Customer, "revenue", 5, total),
        "top_products": _ranked(db, Product, "revenue", 5, total),
        "fast_moving_products": _ranked(db, Product, "units", 3, total),
        "monthly": monthly,
    }
