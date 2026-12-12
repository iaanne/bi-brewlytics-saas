from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Transaction, User
from app.dependencies import get_current_user
from app.schemas import KPIOut

router = APIRouter()


@router.get("/kpi", response_model=KPIOut)
def kpi(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Transaction).filter(Transaction.owner_id == user.id).all()
    if not rows:
        return KPIOut(total_transactions=0, total_revenue=0.0, avg_basket=0.0,
                      top_product=None, unique_products=0, unique_outlets=0)
    total_tx = len(set(r.transaction_id for r in rows))
    revenue = sum(r.revenue or r.qty * r.price for r in rows)
    products = {}
    for r in rows:
        products[r.product] = products.get(r.product, 0) + r.qty
    top = max(products, key=products.get) if products else None
    return KPIOut(
        total_transactions=total_tx,
        total_revenue=round(revenue, 2),
        avg_basket=round(revenue / total_tx, 2) if total_tx else 0.0,
        top_product=top,
        unique_products=len(products),
        unique_outlets=len(set(r.outlet for r in rows)),
    )


@router.get("/sales-by-time")
def sales_by_time(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Transaction).filter(Transaction.owner_id == user.id).all()
    agg = {}
    for r in rows:
        key = r.date.strftime("%Y-%m-%d")
        agg[key] = agg.get(key, 0) + (r.revenue or r.qty * r.price)
    return [{"date": k, "revenue": round(v, 2)} for k, v in sorted(agg.items())]


@router.get("/top-products")
def top_products(limit: int = 10, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Transaction).filter(Transaction.owner_id == user.id).all()
    agg = {}
    for r in rows:
        agg[r.product] = agg.get(r.product, 0) + r.qty
    sorted_items = sorted(agg.items(), key=lambda x: x[1], reverse=True)[:limit]
    return [{"product": p, "qty": q} for p, q in sorted_items]


@router.get("/by-outlet")
def by_outlet(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Transaction).filter(Transaction.owner_id == user.id).all()
    agg = {}
    for r in rows:
        agg[r.outlet] = agg.get(r.outlet, 0) + (r.revenue or r.qty * r.price)
    return [{"outlet": k, "revenue": round(v, 2)} for k, v in agg.items()]
