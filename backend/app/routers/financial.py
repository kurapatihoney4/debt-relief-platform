from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.dependencies import get_current_user
from app.services.financial_engine import compute_financial_health

router = APIRouter(prefix="/api/financial", tags=["Financial Analysis"])


@router.get("/health", response_model=schemas.FinancialHealthOut)
def get_financial_health(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    loans = db.query(models.Loan).filter(models.Loan.owner_id == current_user.id).all()
    result = compute_financial_health(current_user.monthly_income, loans)
    return result
