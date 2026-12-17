from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import date
from .database import engine, SessionLocal, Base
from . import models, crud, schemas

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Ozon/WB Analytics API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/products")
def create_product(data: schemas.ProductCreate, db: Session = Depends(get_db)):
    return crud.add_product(db, data.name)

@app.post("/purchases")
def create_purchase(data: schemas.PurchaseCreate, db: Session = Depends(get_db)):
    return crud.add_purchase(db, data.product_id, data.quantity, data.unit_cost, data.date)

@app.post("/sales")
def create_sale(data: schemas.SaleCreate, db: Session = Depends(get_db)):
    try:
        sale, cost = crud.add_sale(db, data.product_id, data.quantity, data.unit_price, data.marketplace, data.date)
        return {"sale_id": sale.id, "cost": cost, "marketplace": sale.marketplace}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/expenses")
def create_expense(data: schemas.ExpenseCreate, db: Session = Depends(get_db)):
    return crud.add_expense(db, data.sale_id, data.commission, data.logistics, data.ads, data.marketplace)

@app.get("/report")
def report(start: date = None, end: date = None, marketplace: str = None, db: Session = Depends(get_db)):
    return crud.get_report(db, start, end, marketplace)

@app.get("/stock")
def stock(db: Session = Depends(get_db)):
    return crud.get_stock(db)