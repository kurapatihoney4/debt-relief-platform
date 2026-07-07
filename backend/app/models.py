from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    monthly_income = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    loans = relationship("Loan", back_populates="owner", cascade="all, delete-orphan")


class Loan(Base):
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    lender_name = Column(String(120), nullable=False)
    loan_type = Column(String(80), default="Personal Loan")
    outstanding_amount = Column(Float, nullable=False)
    emi_amount = Column(Float, nullable=False)
    overdue_months = Column(Integer, default=0)
    interest_rate = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="loans")
    settlements = relationship("Settlement", back_populates="loan", cascade="all, delete-orphan")
    negotiations = relationship("NegotiationHistory", back_populates="loan", cascade="all, delete-orphan")


class Settlement(Base):
    __tablename__ = "settlements"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=False)

    recommended_settlement_percentage = Column(Float, nullable=False)
    recommended_settlement_amount = Column(Float, nullable=False)
    debt_stress_score = Column(Float, nullable=False)
    debt_stress_level = Column(String(40), nullable=False)
    monthly_surplus = Column(Float, nullable=False)
    emi_to_income_ratio = Column(Float, nullable=False)
    financial_health_score = Column(Float, nullable=False)
    financial_health_label = Column(String(40), nullable=False)
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    loan = relationship("Loan", back_populates="settlements")


class NegotiationHistory(Base):
    __tablename__ = "negotiation_history"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=False)

    strategy_summary = Column(Text, nullable=False)
    letter_content = Column(Text, nullable=False)
    tone = Column(String(40), default="professional")
    generated_by = Column(String(20), default="gemini")  # "gemini" or "rule_based"
    created_at = Column(DateTime, default=datetime.utcnow)

    loan = relationship("Loan", back_populates="negotiations")
