import io

import pandas as pd
from sqlalchemy.orm import Session

from ..models import Customer, Order, Product

REQUIRED_COLUMNS = ["order_id", "order_date", "customer_name", "product_name", "quantity", "unit_price"]


def process_csv(content: bytes, db: Session) -> dict:
    """Validate a sales CSV and load it into the database (append, de-duplicated by order_id)."""
    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception:
        raise ValueError("Could not read the file as a CSV.")

    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(missing)}. "
                         f"Expected: {', '.join(REQUIRED_COLUMNS)} (+ optional category).")

    total_rows = len(df)
    if "category" not in df.columns:
        df["category"] = "General"
    df["category"] = df["category"].fillna("General").astype(str).str.strip()

    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    for col in ("order_id", "customer_name", "product_name"):
        df[col] = df[col].astype(str).str.strip().replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})

    df = df.dropna(subset=REQUIRED_COLUMNS)
    df = df[(df["quantity"] > 0) & (df["unit_price"] >= 0)]
    invalid_skipped = total_rows - len(df)
    valid_rows = len(df)

    df = df.drop_duplicates(subset="order_id", keep="first")
    existing_ids = {r[0] for r in db.query(Order.order_id).all()}
    df = df[~df["order_id"].isin(existing_ids)]
    duplicates_skipped = valid_rows - len(df)

    if df.empty:
        return _result(total_rows, 0, duplicates_skipped, invalid_skipped)

    try:
        customers = {c.name: c.id for c in db.query(Customer).all()}
        new_customers = [Customer(name=n) for n in df["customer_name"].unique() if n not in customers]
        db.add_all(new_customers)

        products = {p.name: p.id for p in db.query(Product).all()}
        first_cat = df.drop_duplicates("product_name").set_index("product_name")["category"].to_dict()
        new_products = [Product(name=n, category=first_cat[n])
                        for n in df["product_name"].unique() if n not in products]
        db.add_all(new_products)
        db.flush()
        customers.update({c.name: c.id for c in new_customers})
        products.update({p.name: p.id for p in new_products})

        db.add_all([
            Order(
                order_id=r.order_id,
                order_date=r.order_date.date(),
                order_month=r.order_date.strftime("%Y-%m"),
                customer_id=customers[r.customer_name],
                product_id=products[r.product_name],
                quantity=int(r.quantity),
                unit_price=round(float(r.unit_price), 2),
                total_amount=round(float(r.quantity) * float(r.unit_price), 2),
            )
            for r in df.itertuples(index=False)
        ])
        db.commit()
    except Exception:
        db.rollback()
        raise
    return _result(total_rows, len(df), duplicates_skipped, invalid_skipped)


def _result(total, inserted, dups, invalid) -> dict:
    return {
        "total_rows": total,
        "inserted": inserted,
        "duplicates_skipped": dups,
        "invalid_skipped": invalid,
        "message": f"Imported {inserted} of {total} rows "
                   f"({dups} duplicate, {invalid} invalid skipped).",
    }
