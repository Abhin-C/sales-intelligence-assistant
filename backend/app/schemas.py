from typing import List, Optional
from pydantic import BaseModel


class UploadResult(BaseModel):
    total_rows: int
    inserted: int
    duplicates_skipped: int
    invalid_skipped: int
    message: str


class Overview(BaseModel):
    total_revenue: float
    total_orders: int
    total_units: int
    unique_customers: int
    avg_order_value: float


class Growth(BaseModel):
    current_month: Optional[str] = None
    current_revenue: float = 0
    previous_month: Optional[str] = None
    previous_revenue: float = 0
    growth_pct: Optional[float] = None


class RankedItem(BaseModel):
    name: str
    revenue: float
    orders: int
    units: int
    share_pct: float


class MonthlyPoint(BaseModel):
    month: str
    revenue: float
    orders: int


class Dashboard(BaseModel):
    has_data: bool
    overview: Optional[Overview] = None
    growth: Optional[Growth] = None
    top_customers: List[RankedItem] = []
    top_products: List[RankedItem] = []
    fast_moving_products: List[RankedItem] = []
    monthly: List[MonthlyPoint] = []


class Insights(BaseModel):
    provider: str
    summary: str
    note: Optional[str] = None
