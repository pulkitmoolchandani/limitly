
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from ..db import get_db
from ..models import Transaction, Direction, User
from ..schemas import EMICalcIn, EMICalcOut, CanSpendIn, CanSpendOut
from ..services.affordability import emi, decision
from ..services.budget_engine import remaining_for
from ..settings import settings
from ..utils.security import get_current_user

router = APIRouter(prefix="/insights", tags=["insights"])

@router.get("/safe_to_spend")
def safe_to_spend(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    now = datetime.utcnow()
    horizon = now + timedelta(days=30)
    # naive: balance = credits - debits last 30d (proxy), upcoming bills = avg of last 3 months for utilities/shopping (skipped for MVP)
    last30 = now - timedelta(days=30)
    txs = db.query(Transaction).filter(Transaction.user_id == user.id, Transaction.ts >= last30, Transaction.ts <= now).all()
    credits = sum(t.amount for t in txs if t.direction == Direction.credit)
    debits = sum(t.amount for t in txs if t.direction == Direction.debit)
    current_balance_proxy = max(0.0, credits - debits)

    buffer = float(settings.safe_buffer_inr)
    min_savings = float(settings.monthly_min_savings_inr)

    safe = max(0.0, current_balance_proxy - min_savings - buffer)
    return {"safe_to_spend_inr": round(safe, 2), "buffer_inr": buffer, "min_savings_inr": min_savings, "balance_proxy_inr": round(current_balance_proxy,2)}

@router.post("/emi", response_model=EMICalcOut)
def emi_calc(payload: EMICalcIn):
    principal = max(0.0, payload.price - payload.downpayment)
    r, e, total_interest = emi(principal, payload.annual_rate_pct, payload.tenure_months)
    return EMICalcOut(
        principal=round(principal,2),
        monthly_rate=r,
        emi=round(e,2),
        total_interest=round(total_interest,2),
        total_payment=round(total_interest + principal,2),
    )

@router.post("/can_spend", response_model=CanSpendOut)
def can_spend(payload: CanSpendIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    remaining = remaining_for(db, user.id, payload.category, payload.merchant)
    safe_resp = safe_to_spend(db, user)  # type: ignore
    safe_amt = safe_resp.get("safe_to_spend_inr", 0.0) if isinstance(safe_resp, dict) else 0.0
    dec, allowed, reasons = decision(remaining, safe_amt, payload.amount)
    return CanSpendOut(decision=dec, allowed_amount=round(allowed,2), reasons=reasons)
