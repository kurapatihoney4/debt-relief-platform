from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.dependencies import get_current_user
from app.services.financial_engine import predict_settlement
from app.routers.loans import _get_owned_loan

router = APIRouter(prefix="/api/settlement", tags=["Settlement Prediction"])


@router.post("/predict", response_model=schemas.SettlementOut, status_code=201)
def predict(
    payload: schemas.SettlementRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    loan = _get_owned_loan(payload.loan_id, db, current_user)
    all_loans = db.query(models.Loan).filter(models.Loan.owner_id == current_user.id).all()

    result = predict_settlement(loan, current_user.monthly_income, all_loans)

    settlement = models.Settlement(loan_id=loan.id, **result)
    db.add(settlement)
    db.commit()
    db.refresh(settlement)
    return settlement


@router.get("/loan/{loan_id}", response_model=List[schemas.SettlementOut])
def get_settlements_for_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    _get_owned_loan(loan_id, db, current_user)  # ownership check
    return (
        db.query(models.Settlement)
        .filter(models.Settlement.loan_id == loan_id)
        .order_by(models.Settlement.created_at.desc())
        .all()
    )
