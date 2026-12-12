"""Data pipeline Brewlytics: ingest -> validate -> clean -> transform.

Setiap tahap mengembalikan catatan (report) supaya kualitas data bisa dilihat
di dashboard. Fungsi `run_pipeline` menerima DataFrame mentah dari CSV dan
mengembalikan DataFrame bersih + laporan per tahap.
"""
from __future__ import annotations

import pandas as pd

REQUIRED_COLS = ["transaction_id", "date", "product"]
NUMERIC_COLS = ["qty", "price"]


def _stage(name: str, status: str, detail: str, before: int, after: int | None = None) -> dict:
    return {
        "stage": name,
        "status": status,
        "detail": detail,
        "rows_in": before,
        "rows_out": after if after is not None else before,
    }


def ingest(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rows = len(df)
    return df.copy(), _stage("ingest", "ok", f"{rows} baris, {len(df.columns)} kolom dibaca", rows)


def validate(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Kolom wajib hilang: {missing}")
    # tambah kolom opsional dengan default
    for col, default in (("outlet", "Outlet 1"), ("qty", 1), ("price", 0.0)):
        if col not in df.columns:
            df[col] = default
    # tanggal harus bisa diparse
    parsed = pd.to_datetime(df["date"], errors="coerce")
    bad_dates = int(parsed.isna().sum())
    if bad_dates == len(df):
        raise ValueError("Semua nilai tanggal tidak valid")
    detail = f"kolom wajib lengkap; {bad_dates} tanggal tidak valid"
    return df, _stage("validate", "warn" if bad_dates else "ok", detail, len(df))


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    before = len(df)
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df = df.dropna(subset=["transaction_id", "product"])
    df["product"] = df["product"].astype(str).str.strip()
    df["outlet"] = df["outlet"].astype(str).str.strip()
    df["transaction_id"] = df["transaction_id"].astype(str).str.strip()
    df = df[df["product"] != ""]
    # dedupe: satu produk sekali per transaksi
    df = df.drop_duplicates(subset=["transaction_id", "product"])
    # tipe numerik
    df["qty"] = pd.to_numeric(df["qty"], errors="coerce").fillna(1).clip(lower=1).astype(int)
    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0.0).clip(lower=0.0)
    removed = before - len(df)
    return df, _stage("clean", "ok", f"{removed} baris dibuang (invalid/duplikat)", before, len(df))


def transform(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    before = len(df)
    df = df.copy()
    df["revenue"] = df["qty"] * df["price"]
    df["date"] = df["date"].apply(lambda x: x.to_pydatetime())
    detail = "revenue dihitung, tipe final ditetapkan"
    return df, _stage("transform", "ok", detail, before, len(df))


def run_pipeline(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    report: list[dict] = []
    df, r = ingest(df); report.append(r)
    df, r = validate(df); report.append(r)
    df, r = clean(df); report.append(r)
    df, r = transform(df); report.append(r)
    if len(df) == 0:
        raise ValueError("Tidak ada baris valid setelah cleaning")
    return df, report
