
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db import get_db
from ..models import Budget, User
from ..schemas import BudgetIn, BudgetOut, BudgetState
from ..utils.security import get_current_user
from ..services.budget_engine import compute_budget_state

router = APIRouter(prefix="/budgets", tags=["budgets"])

@router.post("/", response_model=BudgetOut)
def upsert_budget(payload: BudgetIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    # simple upsert by (user, category, merchant, window)
    b = db.query(Budget).filter(
        Budget.user_id == None,
        Budget.category == payload.category,
        Budget.merchant == payload.merchant,
        Budget.window == payload.window,
    ).first()
    if b:
        b.cap_amount = payload.cap_amount
        b.warn_pct = payload.warn_pct
        b.hard_block = payload.hard_block
    else:
        b = Budget(user_id=user.id, **payload.model_dump())
        db.add(b)
    db.commit(); db.refresh(b)
    return b

@router.get("/state", response_model=list[BudgetState])
def state(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return compute_budget_state(db, user.id)
