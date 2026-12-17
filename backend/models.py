from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date
from .database import Base

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)

class MarketplaceSKU(Base):
    __tablename__ = "marketplace_sku"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    marketplace = Column(String)
    external_sku = Column(String)

class Purchase(Base):
    __tablename__ = "purchases"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    date = Column(Date)
    quantity = Column(Integer)
    unit_cost = Column(Float)

class Sale(Base):
    __tablename__ = "sales"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    marketplace_sku_id = Column(Integer, ForeignKey("marketplace_sku.id"))
    marketplace = Column(String)
    date = Column(Date)
    quantity = Column(Integer)
    unit_price = Column(Float)

class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    sale_id = Column(Integer, ForeignKey("sales.id"))
    marketplace = Column(String)
    commission = Column(Float, default=0)
    logistics = Column(Float, default=0)
    ads = Column(Float, default=0)

class FifoLayer(Base):
    __tablename__ = "fifo_layers"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    purchase_id = Column(Integer, ForeignKey("purchases.id"))
    remaining_qty = Column(Integer)
    unit_cost = Column(Float)