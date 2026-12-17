import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..database import Base
from .. import models, crud

engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)

def test_fifo():
    db = TestingSessionLocal()
    p = crud.add_product(db, "Товар А")
    crud.add_purchase(db, p.id, 2, 800)
    crud.add_purchase(db, p.id, 3, 1000)
    cost = crud.sell_fifo(db, p.id, 4)
    assert cost == 2*800 + 2*1000

def test_profit():
    db = TestingSessionLocal()
    p = crud.add_product(db, "Товар Б")
    crud.add_purchase(db, p.id, 5, 600)
    sale, cost = crud.add_sale(db, p.id, 2, 1200, "ozon")
    crud.add_expense(db, sale.id, 240, 120, 80, "ozon")
    report = crud.get_report(db)
    assert report["revenue"] == 2400
    assert report["expenses"] == 440
    assert report["profit"] == 1960