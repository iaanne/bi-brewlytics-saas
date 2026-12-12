"""Muat dataset ke database lewat pipeline yang sama dengan upload.

Membuat user demo (kalau belum ada) lalu menjalankan pipeline dan mengisi tabel
transactions + pipeline_runs. Jalankan: python -m scripts.load_dataset
"""
import json
import os
from datetime import datetime

import pandas as pd

from app.database import Base, engine, SessionLocal
from app.models import User, Transaction, PipelineRun
from app.services.pipeline import run_pipeline
from app.security import hash_password

DEMO_EMAIL = "demo@brewlytics.id"
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "demo12345")


def get_or_create_demo(db) -> User:
    user = db.query(User).filter(User.email == DEMO_EMAIL).first()
    if user:
        return user
    user = User(email=DEMO_EMAIL, hashed_password=hash_password(DEMO_PASSWORD),
                full_name="Demo Brewlytics", outlet_name="Kedai Demo")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def main(csv_path: str | None = None):
    Base.metadata.create_all(bind=engine)
    csv_path = csv_path or os.path.join(os.path.dirname(__file__), "..", "data", "transactions.csv")
    raw = pd.read_csv(csv_path)
    df, report = run_pipeline(raw)

    db = SessionLocal()
    try:
        user = get_or_create_demo(db)
        db.query(Transaction).filter(Transaction.owner_id == user.id).delete()
        for _, r in df.iterrows():
            db.add(Transaction(
                owner_id=user.id, transaction_id=str(r["transaction_id"]),
                date=r["date"], product=str(r["product"]), outlet=str(r["outlet"]),
                qty=int(r["qty"]), price=float(r["price"]), revenue=float(r["revenue"]),
            ))
        db.add(PipelineRun(owner_id=user.id, filename=os.path.basename(csv_path),
                           rows_in=len(raw), rows_out=len(df),
                           report=json.dumps(report), created_at=datetime.utcnow()))
        db.commit()
        print(f"Dimuat {len(df)} baris untuk {DEMO_EMAIL}")
        for s in report:
            print(f"  {s['stage']}: {s['rows_in']} -> {s['rows_out']} ({s['status']})")
    finally:
        db.close()


if __name__ == "__main__":
    main()
