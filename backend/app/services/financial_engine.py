"""
Financial Health Engine + Debt Stress Analyzer + Settlement Prediction Engine.

This module implements the deterministic, rule-based financial intelligence
that powers Scenario 1 (settlement recommendations) and Scenario 3 (financial
health tracking). It intentionally does NOT depend on any external AI model,
so results are explainable, reproducible, and always available even if the
Gemini API is down or unconfigured.
"""

from typing import List
from app import models


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def compute_financial_health(monthly_income: float, loans: List[models.Loan]) -> dict:
    """
    Aggregates all of a borrower's loans into a single financial health
    snapshot: EMI-to-income ratio, monthly surplus, debt stress score/level,
    an overall financial health score/label, and plain-language guidance.
    """
    total_emi = sum(loan.emi_amount for loan in loans)
    total_outstanding = sum(loan.outstanding_amount for loan in loans)
    max_overdue = max((loan.overdue_months for loan in loans), default=0)

    income = monthly_income if monthly_income > 0 else 1.0  # avoid div/0
    emi_to_income_ratio = round((total_emi / income) * 100, 2)
    monthly_surplus = round(monthly_income - total_emi, 2)

    # --- Debt Stress Score (0-100, higher = more stress) ---
    # Weighted blend of EMI burden and overdue severity.
    emi_component = _clamp(emi_to_income_ratio, 0, 100) * 0.7
    overdue_component = _clamp(max_overdue * 8, 0, 100) * 0.3
    debt_stress_score = round(_clamp(emi_component + overdue_component, 0, 100), 2)

    if debt_stress_score < 30:
        debt_stress_level = "Low"
    elif debt_stress_score < 60:
        debt_stress_level = "Moderate"
    elif debt_stress_score < 80:
        debt_stress_level = "High"
    else:
        debt_stress_level = "Critical"

    # --- Financial Health Score (0-100, higher = healthier) ---
    financial_health_score = round(_clamp(100 - debt_stress_score, 0, 100), 2)
    if financial_health_score >= 70:
        financial_health_label = "Healthy"
    elif financial_health_score >= 45:
        financial_health_label = "Needs Attention"
    else:
        financial_health_label = "At Risk"

    guidance = _build_guidance(
        emi_to_income_ratio, monthly_surplus, max_overdue, debt_stress_level
    )

    return {
        "monthly_income": round(monthly_income, 2),
        "total_emi": round(total_emi, 2),
        "monthly_surplus": monthly_surplus,
        "emi_to_income_ratio": emi_to_income_ratio,
        "debt_stress_score": debt_stress_score,
        "debt_stress_level": debt_stress_level,
        "financial_health_score": financial_health_score,
        "financial_health_label": financial_health_label,
        "total_outstanding": round(total_outstanding, 2),
        "guidance": guidance,
    }


def _build_guidance(emi_ratio, surplus, overdue, stress_level) -> List[str]:
    tips = []
    if emi_ratio > 50:
        tips.append(
            "Your EMI obligations exceed 50% of income — prioritize settlement "
            "or restructuring over taking any new credit."
        )
    if surplus < 0:
        tips.append(
            "Your EMIs currently exceed your income. Contact lenders proactively "
            "to negotiate a reduced payment plan before accounts go further overdue."
        )
    if overdue >= 3:
        tips.append(
            "Accounts overdue 3+ months are at higher risk of collections or legal "
            "action — settlement negotiation is strongly recommended now."
        )
    if stress_level in ("High", "Critical"):
        tips.append(
            "Consider consolidating smaller debts first, since closing them "
            "improves your credit utilization quickly."
        )
    if not tips:
        tips.append(
            "Your debt position looks manageable. Keep EMI payments on schedule "
            "and maintain at least a 20% monthly income buffer."
        )
    return tips


def predict_settlement(loan: models.Loan, monthly_income: float, all_loans: List[models.Loan]) -> dict:
    """
    Settlement Prediction Engine: estimates a realistic settlement percentage
    (of the outstanding amount) a lender might reasonably accept, based on
    overdue duration, EMI burden, and overall borrower stress.
    """
    health = compute_financial_health(monthly_income, all_loans)

    # Base settlement discount grows with overdue months (lenders are more
    # willing to settle for less the longer an account has gone unpaid),
    # and with borrower stress level (genuine hardship supports a stronger ask).
    base_discount = _clamp(loan.overdue_months * 3.5, 0, 45)  # up to 45%
    stress_bonus = {
        "Low": 0,
        "Moderate": 5,
        "High": 12,
        "Critical": 20,
    }[health["debt_stress_level"]]

    total_discount_pct = _clamp(base_discount + stress_bonus, 5, 65)
    settlement_percentage = round(100 - total_discount_pct, 2)  # % of original owed
    settlement_amount = round(loan.outstanding_amount * settlement_percentage / 100, 2)

    notes = (
        f"Based on {loan.overdue_months} month(s) overdue and a '{health['debt_stress_level']}' "
        f"debt stress level, lenders in similar situations typically accept "
        f"{settlement_percentage}% of the outstanding balance "
        f"(~a {round(total_discount_pct)}% reduction). Use this as a starting "
        "anchor in negotiation, not a final offer."
    )

    return {
        "recommended_settlement_percentage": settlement_percentage,
        "recommended_settlement_amount": settlement_amount,
        "debt_stress_score": health["debt_stress_score"],
        "debt_stress_level": health["debt_stress_level"],
        "monthly_surplus": health["monthly_surplus"],
        "emi_to_income_ratio": health["emi_to_income_ratio"],
        "financial_health_score": health["financial_health_score"],
        "financial_health_label": health["financial_health_label"],
        "notes": notes,
    }
