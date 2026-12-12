import json
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    outlet_name = Column(String)
    is_active = Column(Boolean, default=True)
    transactions = relationship("Transaction", back_populates="owner")


class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    transaction_id = Column(String, index=True)
    date = Column(DateTime, index=True)
    product = Column(String, index=True)
    outlet = Column(String, index=True)
    qty = Column(Integer, default=1)
    price = Column(Float, default=0.0)
    revenue = Column(Float, default=0.0)
    owner = relationship("User", back_populates="transactions")


class PipelineRun(Base):
    __tablename__ = "pipeline_runs"
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String)
    rows_in = Column(Integer, default=0)
    rows_out = Column(Integer, default=0)
    report = Column(Text)  # JSON string laporan per tahap
    created_at = Column(DateTime)

    @property
    def report_list(self):
        return json.loads(self.report) if self.report else []