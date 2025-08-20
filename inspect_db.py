from app.db import SessionLocal
from app.models import Transaction  # adjust import if needed

db = SessionLocal()
txs = db.query(Transaction).all()

for t in txs:
    print(t.id, t.ts, t.amount, t.direction, t.category, t.merchant)

db.close()