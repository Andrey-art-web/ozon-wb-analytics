from pydantic import BaseModel
from typing import Optional
from datetime import date

class ProductCreate(BaseModel):
    name: str

class PurchaseCreate(BaseModel):
    product_id: int
    quantity: int
    unit_cost: float
    date: Optional[date] = None

class SaleCreate(BaseModel):
    product_id: int
    quantity: int
    unit_price: float
    marketplace: str = "ozon"
    date: Optional[date] = None

class ExpenseCreate(BaseModel):
    sale_id: int
    marketplace: str = "ozon"
    commission: float = 0
    logistics: float = 0
    ads: float = 0