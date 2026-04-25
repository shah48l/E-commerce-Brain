from datetime import date
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Product, DailySale


async def get_low_stock_products(
    session: AsyncSession,
    threshold: int = 20
) -> list[dict]:
    """Get products at or below stock threshold"""
    result = await session.execute(
        select(Product)
        .where(
            Product.stock_level <= threshold,
            Product.is_active == True
        )
        .order_by(Product.stock_level.asc())
    )
    products = result.scalars().all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "sku": p.sku,
            "category": p.category,
            "stock_level": p.stock_level,
            "reorder_point": p.reorder_point,
            "is_critical": p.stock_level <= 5
        }
        for p in products
    ]


async def get_stockout_impact(
    session: AsyncSession,
    target_date: date
) -> dict:
    """
    Find products with critically low stock
    and their sales performance on target date
    """
    # Get critical stock products
    low_stock = await get_low_stock_products(session, threshold=15)
    critical_skus = [p["sku"] for p in low_stock if p["is_critical"]]

    if not critical_skus:
        return {
            "critical_products": [],
            "estimated_lost_revenue": 0,
            "impact": "none"
        }

    # Get their sales on target date vs previous week
    result = await session.execute(
        select(
            Product.name,
            Product.sku,
            Product.stock_level,
            func.sum(DailySale.revenue).label("revenue"),
            func.sum(DailySale.orders).label("orders")
        )
        .join(DailySale, Product.id == DailySale.product_id)
        .where(
            DailySale.sale_date == target_date,
            Product.stock_level <= 10
        )
        .group_by(Product.id, Product.name, Product.sku, Product.stock_level)
    )
    rows = result.fetchall()

    return {
        "critical_products": [
            {
                "name": r.name,
                "sku": r.sku,
                "stock_level": r.stock_level,
                "revenue_on_drop_date": float(r.revenue or 0),
                "orders_on_drop_date": int(r.orders or 0)
            }
            for r in rows
        ],
        "impact": "high" if len(rows) >= 2 else "medium"
    }