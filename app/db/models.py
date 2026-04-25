from sqlalchemy import (
    Column, Integer, String, Numeric, Boolean,
    Date, Text, ForeignKey, TIMESTAMP, ARRAY,
    UniqueConstraint, Index
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func

Base = declarative_base()

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    sku = Column(String(100), unique=True, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    stock_level = Column(Integer, nullable=False, default=0)
    reorder_point = Column(Integer, nullable=False, default=50)
    reorder_qty = Column(Integer, nullable=False, default=200)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now()
    )
    updated_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    # Relationships
    sales = relationship("DailySale", back_populates="product")
    tickets = relationship("SupportTicket", back_populates="product")


class DailySale(Base):
    __tablename__ = "daily_sales"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )
    sale_date = Column(Date, nullable=False)
    region = Column(String(100), nullable=False)
    orders = Column(Integer, nullable=False, default=0)
    units_sold = Column(Integer, nullable=False, default=0)
    revenue = Column(Numeric(12, 2), nullable=False, default=0.00)
    avg_order_value = Column(Numeric(10, 2), nullable=False, default=0.00)
    returns = Column(Integer, nullable=False, default=0)
    created_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now()
    )

    # Composite unique constraint
    __table_args__ = (
        UniqueConstraint(
            "product_id",
            "sale_date",
            "region",
            name="uq_sales_product_date_region"
        ),
    )

    # Relationships
    product = relationship("Product", back_populates="sales")


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    channel = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False, default="active")
    budget = Column(Numeric(10, 2), nullable=False)
    spend = Column(Numeric(10, 2), nullable=False, default=0.00)
    impressions = Column(Integer, nullable=False, default=0)
    clicks = Column(Integer, nullable=False, default=0)
    conversions = Column(Integer, nullable=False, default=0)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    target_region = Column(String(100), nullable=True)
    created_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now()
    )
    updated_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


class SupportTicket(Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticket_date = Column(Date, nullable=False)
    issue_type = Column(String(100), nullable=False)
    sentiment = Column(String(50), nullable=False)
    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=True
    )
    region = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    is_resolved = Column(Boolean, nullable=False, default=False)
    resolution_time = Column(Integer, nullable=True)
    created_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now()
    )

    # Relationships
    product = relationship("Product", back_populates="tickets")


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    incident_date = Column(Date, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    root_cause = Column(Text, nullable=False)
    affected_areas = Column(ARRAY(String), nullable=True)
    actions_taken = Column(JSONB, nullable=False, default=list)
    outcome = Column(Text, nullable=True)
    revenue_impact = Column(Numeric(12, 2), nullable=True)
    was_resolved = Column(Boolean, nullable=False, default=False)
    resolved_at = Column(TIMESTAMP(timezone=True), nullable=True)
    embedding_id = Column(String(255), nullable=True)
    created_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now()
    )