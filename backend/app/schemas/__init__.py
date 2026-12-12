from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    outlet_name: Optional[str] = None


class UserOut(BaseModel):
    id: int
    email: str
    full_name: Optional[str] = None
    outlet_name: Optional[str] = None
    is_active: bool

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TransactionOut(BaseModel):
    transaction_id: Optional[str]
    date: datetime
    product: str
    outlet: Optional[str]
    qty: int
    price: float

    class Config:
        from_attributes = True


class KPIOut(BaseModel):
    total_transactions: int
    total_revenue: float
    avg_basket: float
    top_product: Optional[str]
    unique_products: int
    unique_outlets: int


class RuleOut(BaseModel):
    antecedent: List[str]
    consequent: List[str]
    support: float
    confidence: float
    lift: float


class RecommendationOut(BaseModel):
    type: str
    title: str
    detail: str
    score: float