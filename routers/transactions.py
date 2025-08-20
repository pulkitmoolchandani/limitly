
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta
from ..db import get_db
from ..models import Transaction, User, Direction
from ..schemas import TransactionIn, TransactionOut, SummaryOut, SMSIngestIn
from ..utils.security import get_current_user
from ..services.categorizer import categorize, extract_amount

router = APIRouter(prefix="/transactions", tags=["transactions"])

@router.post("/", response_model=TransactionOut)
def create_tx(
    payload: TransactionIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)  # <-- inject user
):
    tx = Transaction(
        user_id=user.id,   # <-- set here
        ts=payload.ts or datetime.utcnow(),
        amount=payload.amount,
        currency=payload.currency,
        direction=payload.direction,
        merchant=payload.merchant,
        category=payload.category,
        account_name=payload.account_name,
        raw_text=payload.raw_text,
        sender=payload.sender
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx

@router.post("/sms-ingest", response_model=TransactionOut)
def sms_ingest(payload: SMSIngestIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    merchant, category = categorize(payload.sender, payload.text)
    amount = payload.amount or extract_amount(payload.text)
    if amount is None:
        raise HTTPException(status_code=400, detail="Amount not found in text; pass amount explicitly.")
    tx = Transaction(
        user_id=user.id, ts=payload.ts or datetime.utcnow(),
        amount=amount, currency="INR", direction=Direction.debit,
        merchant=merchant, category=category, raw_text=payload.text, sender=payload.sender
    )
    db.add(tx); db.commit(); db.refresh(tx)
    return tx

@router.get("/summary", response_model=SummaryOut)
def summary(window: str = Query("month", enum=["week","month","30d"]), db: Session = Depends(get_db)):
    now = datetime.utcnow()
    if window == "week":
        start = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=7)
    elif window == "30d":
        end = now; start = now - timedelta(days=30)
    else:
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = (start.replace(month=start.month+1) if start.month < 12 else start.replace(year=start.year+1, month=1))

    txs = db.query(Transaction).filter(Transaction.ts >= start, Transaction.ts < end).all()
    total_spent = sum(t.amount for t in txs if t.direction == "debit")
    total_received = sum(t.amount for t in txs if t.direction == "credit")

    by_cat = {}
    by_merch = {}
    for t in txs:
        if t.direction == "debit":
            if t.category: by_cat[t.category] = by_cat.get(t.category, 0.0) + t.amount
            if t.merchant: by_merch[t.merchant] = by_merch.get(t.merchant, 0.0) + t.amount

    return SummaryOut(total_spent=total_spent, total_received=total_received, by_category=by_cat, by_merchant=by_merch)
