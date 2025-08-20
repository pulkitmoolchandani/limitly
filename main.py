
from fastapi import FastAPI
from .db import Base, engine
from .routers import auth, transactions, budgets, insights
from .settings import settings

# create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.include_router(auth.router)
app.include_router(transactions.router)
app.include_router(budgets.router)
app.include_router(insights.router)

@app.get("/healthz")
def healthz():
    return {"status": "ok"}
