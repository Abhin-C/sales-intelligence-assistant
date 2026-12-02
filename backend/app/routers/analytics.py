from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import Dashboard, Insights
from ..services import ai_service, analytics_service, forecast_service

router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/dashboard", response_model=Dashboard)
def get_dashboard(db: Session = Depends(get_db)):
    return analytics_service.dashboard(db)


@router.get("/forecast")
def get_forecast(db: Session = Depends(get_db)):
    return forecast_service.forecast_next_month(analytics_service.monthly_revenue(db))


@router.post("/insights", response_model=Insights)
def get_insights(db: Session = Depends(get_db)):
    dash = analytics_service.dashboard(db)
    if not dash["has_data"]:
        return {"provider": "none", "summary": "Upload sales data first to generate insights."}
    forecast = forecast_service.forecast_next_month(dash["monthly"])
    return ai_service.generate_insights(ai_service.build_context(dash, forecast))
