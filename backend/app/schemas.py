from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ---------- Auth ----------

class UserCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6)
    monthly_income: float = Field(0.0, ge=0)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: EmailStr
    monthly_income: float
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class UserUpdateIncome(BaseModel):
    monthly_income: float = Field(..., ge=0)


# ---------- Loans ----------

class LoanCreate(BaseModel):
    lender_name: str = Field(..., min_length=1, max_length=120)
    loan_type: str = "Personal Loan"
    outstanding_amount: float = Field(..., gt=0)
    emi_amount: float = Field(..., ge=0)
    overdue_months: int = Field(0, ge=0)
    interest_rate: float = Field(0.0, ge=0)


class LoanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    lender_name: str
    loan_type: str
    outstanding_amount: float
    emi_amount: float
    overdue_months: int
    interest_rate: float
    created_at: datetime


# ---------- Financial / Settlement ----------

class FinancialHealthOut(BaseModel):
    monthly_income: float
    total_emi: float
    monthly_surplus: float
    emi_to_income_ratio: float
    debt_stress_score: float
    debt_stress_level: str
    financial_health_score: float
    financial_health_label: str
    total_outstanding: float
    guidance: List[str]


class SettlementRequest(BaseModel):
    loan_id: int


class SettlementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    loan_id: int
    recommended_settlement_percentage: float
    recommended_settlement_amount: float
    debt_stress_score: float
    debt_stress_level: str
    monthly_surplus: float
    emi_to_income_ratio: float
    financial_health_score: float
    financial_health_label: str
    notes: str
    created_at: datetime


# ---------- Negotiation ----------

class NegotiationRequest(BaseModel):
    loan_id: int
    tone: str = Field("professional", pattern="^(professional|assertive|empathetic)$")
    target_settlement_percentage: Optional[float] = Field(None, ge=10, le=90)


class NegotiationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    loan_id: int
    strategy_summary: str
    letter_content: str
    tone: str
    generated_by: str
    created_at: datetime
