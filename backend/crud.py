from sqlalchemy.orm import Session
from . import models
from datetime import date

def add_product(db: Session, name: str):
    p = models.Product(name=name)
    db.add(p); db.commit(); db.refresh(p)
    return p

def add_purchase(db: Session, product_id: int, quantity: int, unit_cost: float, dt=None):
    dt = dt or date.today()
    p = models.Purchase(product_id=product_id, date=dt, quantity=quantity, unit_cost=unit_cost)
    db.add(p); db.commit(); db.refresh(p)
    layer = models.FifoLayer(product_id=product_id, purchase_id=p.id, remaining_qty=quantity, unit_cost=unit_cost)
    db.add(layer); db.commit()
    return p

def sell_fifo(db: Session, product_id: int, quantity: int):
    layers = db.query(models.FifoLayer).filter_by(product_id=product_id).order_by(models.FifoLayer.purchase_id).all()
    cost = 0
    remaining = quantity
    for layer in layers:
        if remaining <= 0: break
        take = min(layer.remaining_qty, remaining)
        cost += take * layer.unit_cost
        layer.remaining_qty -= take
        remaining -= take
    if remaining > 0:
        raise ValueError("Not enough stock")
    db.commit()
    return cost

def add_sale(db: Session, product_id: int, quantity: int, unit_price: float, marketplace: str = "ozon", dt=None):
    dt = dt or date.today()
    cost = sell_fifo(db, product_id, quantity)
    sale = models.Sale(
        product_id=product_id,
        date=dt,
        quantity=quantity,
        unit_price=unit_price,
        marketplace=marketplace
    )
    db.add(sale); db.commit(); db.refresh(sale)
    return sale, cost

def add_expense(db: Session, sale_id: int, commission: float, logistics: float, ads: float, marketplace: str = "ozon"):
    e = models.Expense(
        sale_id=sale_id,
        marketplace=marketplace,
        commission=commission,
        logistics=logistics,
        ads=ads
    )
    db.add(e); db.commit(); db.refresh(e)
    return e

def get_report(db: Session, start=None, end=None, marketplace=None):
    q_sales = db.query(models.Sale)
    q_exp = db.query(models.Expense)

    if start:
        q_sales = q_sales.filter(models.Sale.date >= start)
    if end:
        q_sales = q_sales.filter(models.Sale.date <= end)
    if marketplace:
        q_sales = q_sales.filter(models.Sale.marketplace == marketplace)
        q_exp = q_exp.filter(models.Expense.marketplace == marketplace)

    sales = q_sales.all()
    expenses = q_exp.all()

    revenue = sum(s.quantity * s.unit_price for s in sales)
    total_exp = sum(e.commission + e.logistics + e.ads for e in expenses)

    return {
        "revenue": revenue,
        "expenses": total_exp,
        "profit": revenue - total_exp,
        "sales_count": len(sales),
        "marketplace": marketplace or "all"
    }

def get_stock(db: Session):
    layers = db.query(models.FifoLayer).filter(models.FifoLayer.remaining_qty > 0).all()
    stock = {}
    for l in layers:
        stock[l.product_id] = stock.get(l.product_id, 0) + l.remaining_qty
    return stock