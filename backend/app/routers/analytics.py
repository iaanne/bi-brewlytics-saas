from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder

from app.database import get_db
from app.models import Transaction, User
from app.dependencies import get_current_user
from app.schemas import RuleOut

router = APIRouter()


def _build_baskets(db, user_id):
    rows = db.query(Transaction).filter(Transaction.owner_id == user_id).all()
    baskets = {}
    for r in rows:
        baskets.setdefault(r.transaction_id, []).append(r.product)
    return list(baskets.values())


@router.get("/market-basket")
def market_basket(min_support: float = 0.01, min_confidence: float = 0.3,
                  db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    baskets = _build_baskets(db, user.id)
    if not baskets:
        return {"rules": [], "note": "Belum ada data"}
    te = TransactionEncoder()
    te_ary = te.fit(baskets).transform(baskets)
    df = pd.DataFrame(te_ary, columns=te.columns_)
    freq = apriori(df, min_support=min_support, use_colnames=True)
    if freq.empty:
        return {"rules": [], "note": "Tidak ada frequent itemset"}
    rules = association_rules(freq, metric="confidence", min_threshold=min_confidence)
    out = []
    for _, r in rules.sort_values("lift", ascending=False).head(50).iterrows():
        out.append({
            "antecedent": sorted(list(r["antecedents"])),
            "consequent": sorted(list(r["consequents"])),
            "support": round(float(r["support"]), 4),
            "confidence": round(float(r["confidence"]), 4),
            "lift": round(float(r["lift"]), 4),
        })
    return {"rules": out, "count": len(out)}


@router.get("/rfm")
def rfm(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Transaction).filter(Transaction.owner_id == user.id).all()
    if not rows:
        return {"segments": []}
    df = pd.DataFrame([{"tid": r.transaction_id, "date": r.date, "product": r.product,
                        "qty": r.qty, "price": r.price} for r in rows])
    # simple per-transaction RFM proxy
    agg = df.groupby("tid").agg(
        recency=("date", "max"),
        frequency=("tid", "count"),
        monetary=("price", lambda x: (x * df.loc[x.index, "qty"]).sum()),
    ).reset_index()
    now = df["date"].max()
    agg["recency_days"] = (now - agg["recency"]).dt.days
    return {"transactions": len(agg), "avg_recency_days": round(float(agg["recency_days"].mean()), 2),
            "avg_frequency": round(float(agg["frequency"].mean()), 2),
            "avg_monetary": round(float(agg["monetary"].mean()), 2)}