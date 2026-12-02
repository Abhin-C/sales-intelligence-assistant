from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Customer, Order, Product
from ..schemas import UploadResult
from ..services.csv_service import process_csv

router = APIRouter(prefix="/api", tags=["data"])


@router.post("/upload", response_model=UploadResult)
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are supported.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    try:
        return process_csv(content, db)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.delete("/data")
def clear_data(db: Session = Depends(get_db)):
    db.query(Order).delete()
    db.query(Customer).delete()
    db.query(Product).delete()
    db.commit()
    return {"message": "All sales data deleted."}
