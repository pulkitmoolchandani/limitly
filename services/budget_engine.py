
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from ..models import Transaction, Budget, Direction
from ..schemas import BudgetState

def month_window(dt: datetime):
    start = dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    if start.month == 12:
        end = start.replace(year=start.year+1, month=1)
    else:
        end = start.replace(month=start.month+1)
    return start, end

def compute_budget_state(db: Session, user_id: int) -> list[BudgetState]:
    now = datetime.utcnow()
    states: list[BudgetState] = []
    budgets = db.query(Budget).filter(Budget.user_id == user_id).all()
    for b in budgets:
        if b.window == "monthly":
            start, end = month_window(now)
        elif b.window == "weekly":
            start = now - timedelta(days=now.weekday())
            start = start.replace(hour=0, minute=0, second=0, microsecond=0)
            end = start + timedelta(days=7)
        else:
            # rolling (30 days)
            end = now
            start = now - timedelta(days=30)

        q = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.direction == Direction.debit,
            Transaction.ts >= start,
            Transaction.ts < end,
        )
        if b.category:
            q = q.filter(Transaction.category == b.category)
        if b.merchant:
            q = q.filter(Transaction.merchant == b.merchant)

        spent = float(q.scalar() or 0.0)
        remaining = max(0.0, b.cap_amount - spent)

        states.append(BudgetState(
            budget_id=b.id,
            category=b.category,
            merchant=b.merchant,
            window=b.window,
            cap_amount=b.cap_amount,
            spent_amount=spent,
            remaining_amount=remaining,
            warn_pct=b.warn_pct,
            hard_block=b.hard_block,
        ))
    return states

def remaining_for(db: Session, user_id: int, category: str, merchant: str | None) -> float:
    states = compute_budget_state(db, user_id)
    best = [s for s in states if s.category == category and (merchant is None or s.merchant == merchant)]
    if not best:
        return float("inf")  # no cap
    return max(s.remaining_amount for s in best)
