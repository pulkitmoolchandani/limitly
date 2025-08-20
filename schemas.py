
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

class Direction(str, Enum):
    debit = "debit"
    credit = "credit"

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TransactionIn(BaseModel):
    ts: Optional[datetime] = None
    amount: float
    currency: str = "INR"
    direction: Direction = Direction.debit
    merchant: Optional[str] = None
    category: Optional[str] = None
    account_name: Optional[str] = None
    raw_text: Optional[str] = None
    sender: Optional[str] = None

class TransactionOut(TransactionIn):
    id: int
    class Config:
        from_attributes = True

class SMSIngestIn(BaseModel):
    sender: str
    text: str
    amount: Optional[float] = None
    ts: Optional[datetime] = None

class BudgetIn(BaseModel):
    category: str
    merchant: Optional[str] = None
    window: str = "monthly"
    cap_amount: float
    warn_pct: int = 80
    hard_block: bool = False

    @field_validator("window")
    @classmethod
    def validate_window(cls, v):
        if v not in {"monthly", "weekly", "rolling"}:
            raise ValueError("window must be monthly|weekly|rolling")
        return v

class BudgetOut(BudgetIn):
    id: int
    class Config:
        from_attributes = True

class BudgetState(BaseModel):
    budget_id: int
    category: str
    merchant: Optional[str]
    window: str
    cap_amount: float
    spent_amount: float
    remaining_amount: float
    warn_pct: int
    hard_block: bool

class SummaryOut(BaseModel):
    total_spent: float
    total_received: float
    by_category: dict
    by_merchant: dict

class EMICalcIn(BaseModel):
    price: float
    downpayment: float = 0.0
    annual_rate_pct: float
    tenure_months: int

class EMICalcOut(BaseModel):
    principal: float
    monthly_rate: float
    emi: float
    total_interest: float
    total_payment: float

class CanSpendIn(BaseModel):
    category: str
    merchant: Optional[str] = None
    amount: float

class CanSpendOut(BaseModel):
    decision: str  # Green/Amber/Red
    allowed_amount: float
    reasons: List[str]
