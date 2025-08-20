
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base
import enum

class Direction(str, enum.Enum):
    debit = "debit"
    credit = "credit"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")
    budgets = relationship("Budget", back_populates="user", cascade="all, delete-orphan")

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    ts = Column(DateTime, default=datetime.utcnow, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="INR")
    direction = Column(Enum(Direction), default=Direction.debit, index=True)
    merchant = Column(String, index=True)
    category = Column(String, index=True)
    account_name = Column(String, nullable=True)
    raw_text = Column(Text, nullable=True)
    sender = Column(String, nullable=True)

    user = relationship("User", back_populates="transactions")

class Budget(Base):
    __tablename__ = "budgets"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    category = Column(String, index=True)
    merchant = Column(String, nullable=True, index=True)
    window = Column(String, default="monthly")  # monthly/weekly/rolling
    cap_amount = Column(Float, nullable=False)
    warn_pct = Column(Integer, default=80)
    hard_block = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="budgets")
