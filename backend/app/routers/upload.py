import io
import json
import pandas as pd
from datetime import datetime
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Transaction, PipelineRun, User
from app.dependencies import get_current_user
from app.services.pipeline import run_pipeline

router = APIRouter()


@router.post("/")
def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db),
               user: User = Depends(get_current_user)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="File harus CSV")
    content = file.file.read()
    try:
        raw = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Gagal membaca CSV: {e}")

    try:
        df, report = run_pipeline(raw)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # load: ganti data lama user dengan hasil pipeline (idempoten per upload)
    db.query(Transaction).filter(Transaction.owner_id == user.id).delete()
    for _, r in df.iterrows():
        db.add(Transaction(
            owner_id=user.id,
            transaction_id=str(r["transaction_id"]),
            date=r["date"],
            product=str(r["product"]),
            outlet=str(r["outlet"]),
            qty=int(r["qty"]),
            price=float(r["price"]),
            revenue=float(r["revenue"]),
        ))
    run = PipelineRun(
        owner_id=user.id,
        filename=file.filename,
        rows_in=len(raw),
        rows_out=len(df),
        report=json.dumps(report),
        created_at=datetime.utcnow(),
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return {
        "pipeline_run_id": run.id,
        "filename": run.filename,
        "rows_in": run.rows_in,
        "rows_out": run.rows_out,
        "report": report,
    }


@router.get("/runs")
def list_runs(limit: int = 20, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    runs = (
        db.query(PipelineRun)
        .filter(PipelineRun.owner_id == user.id)
        .order_by(PipelineRun.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": r.id,
            "filename": r.filename,
            "rows_in": r.rows_in,
            "rows_out": r.rows_out,
            "created_at": r.created_at,
            "report": r.report_list,
        }
        for r in runs
    ]
