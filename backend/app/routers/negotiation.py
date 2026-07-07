from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.dependencies import get_current_user
from app.services.financial_engine import predict_settlement, compute_financial_health
from app.services.gemini_service import generate_negotiation
from app.routers.loans import _get_owned_loan

router = APIRouter(prefix="/api/negotiation", tags=["AI Negotiation"])


@router.post("/generate", response_model=schemas.NegotiationOut, status_code=201)
def generate(
    payload: schemas.NegotiationRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    loan = _get_owned_loan(payload.loan_id, db, current_user)
    all_loans = db.query(models.Loan).filter(models.Loan.owner_id == current_user.id).all()

    settlement_info = predict_settlement(loan, current_user.monthly_income, all_loans)
    health = compute_financial_health(current_user.monthly_income, all_loans)

    settlement_pct = payload.target_settlement_percentage or settlement_info[
        "recommended_settlement_percentage"
    ]
    settlement_amount = round(loan.outstanding_amount * settlement_pct / 100, 2)

    ai_result = generate_negotiation(
        borrower_name=current_user.full_name,
        lender_name=loan.lender_name,
        loan_type=loan.loan_type,
        outstanding_amount=loan.outstanding_amount,
        emi_amount=loan.emi_amount,
        overdue_months=loan.overdue_months,
        monthly_income=current_user.monthly_income,
        monthly_surplus=health["monthly_surplus"],
        settlement_percentage=settlement_pct,
        settlement_amount=settlement_amount,
        tone=payload.tone,
    )

    record = models.NegotiationHistory(
        loan_id=loan.id,
        strategy_summary=ai_result["strategy_summary"],
        letter_content=ai_result["letter_content"],
        tone=payload.tone,
        generated_by=ai_result["generated_by"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/loan/{loan_id}", response_model=List[schemas.NegotiationOut])
def get_negotiation_history(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    _get_owned_loan(loan_id, db, current_user)  # ownership check
    return (
        db.query(models.NegotiationHistory)
        .filter(models.NegotiationHistory.loan_id == loan_id)
        .order_by(models.NegotiationHistory.created_at.desc())
        .all()
    )


@router.get("/history", response_model=List[schemas.NegotiationOut])
def get_all_negotiation_history(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.NegotiationHistory)
        .join(models.Loan)
        .filter(models.Loan.owner_id == current_user.id)
        .order_by(models.NegotiationHistory.created_at.desc())
        .all()
    )
