from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Transaction, User
from app.dependencies import get_current_user
from app.schemas import RecommendationOut

router = APIRouter()


@router.get("/", response_model=list[RecommendationOut])
def recommend(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Transaction).filter(Transaction.owner_id == user.id).all()
    recs = []
    if not rows:
        return recs
    # top product
    counts = {}
    for r in rows:
        counts[r.product] = counts.get(r.product, 0) + r.qty
    top = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:3]
    for p, q in top:
        recs.append(RecommendationOut(
            type="promo", title=f"Promo untuk {p}",
            detail=f"{p} adalah produk terlaris ({q} unit). Pertimbangkan bundling atau diskon volume.",
            score=round(q / max(counts.values()), 2),
        ))
    # low mover
    for p, q in sorted(counts.items(), key=lambda x: x[1])[:2]:
        recs.append(RecommendationOut(
            type="placement", title=f"Review placement {p}",
            detail=f"{p} penjualan rendah ({q} unit). Pertimbangkan repositioning atau promo silang.",
            score=round(q / max(counts.values()), 2),
        ))
    # outlet comparison
    outlet_rev = {}
    for r in rows:
        outlet_rev[r.outlet] = outlet_rev.get(r.outlet, 0) + r.qty * r.price
    if len(outlet_rev) > 1:
        best = max(outlet_rev, key=outlet_rev.get)
        recs.append(RecommendationOut(
            type="insight", title=f"Outlet terbaik: {best}",
            detail=f"{best} menghasilkan revenue tertinggi. Replikasi strateginya ke outlet lain.",
            score=1.0,
        ))
    return recs