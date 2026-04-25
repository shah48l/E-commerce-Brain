from datetime import date, timedelta
from sqlalchemy import select, func, cast, Date
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import DailySale, Product
from decimal import Decimal


async def get_daily_revenue(
    session: AsyncSession,
    target_date: date
) -> dict:
    """Get total revenue and orders for a specific date"""
    result = await session.execute(
        select(
            func.sum(DailySale.revenue).label("total_revenue"),
            func.sum(DailySale.orders).label("total_orders"),
            func.sum(DailySale.units_sold).label("total_units"),
            func.sum(DailySale.returns).label("total_returns")
        ).where(DailySale.sale_date == target_date)
    )
    row = result.fetchone()
    return {
        "date": str(target_date),
        "total_revenue": float(row.total_revenue or 0),
        "total_orders": int(row.total_orders or 0),
        "total_units": int(row.total_units or 0),
        "total_returns": int(row.total_returns or 0)
    }


async def compare_revenue(
    session: AsyncSession,
    target_date: date,
    compare_days: int = 7
) -> dict:
    """Compare target date revenue vs previous N days average"""
    compare_date = target_date - timedelta(days=compare_days)

    # Target date
    target = await get_daily_revenue(session, target_date)

    # Average of previous period
    result = await session.execute(
        select(
            func.avg(DailySale.revenue).label("avg_revenue"),
            func.avg(DailySale.orders).label("avg_orders")
        ).where(
            DailySale.sale_date.between(compare_date, target_date - timedelta(days=1))
        )
    )
    row = result.fetchone()
    avg_revenue = float(row.avg_revenue or 0)
    avg_orders = float(row.avg_orders or 0)

    target_revenue = float(target["total_revenue"])
    pct_change = (
        ((target_revenue - avg_revenue) / avg_revenue * 100)
        if avg_revenue > 0 else 0
    )

    return {
        "target_date": str(target_date),
        "target_revenue": target_revenue,
        "target_orders": target["total_orders"],
        "avg_revenue_prev_7d": round(avg_revenue, 2),
        "pct_change": round(pct_change, 2),
        "is_drop": pct_change < -5
    }


async def compare_revenue(
    session: AsyncSession,
    target_date: date,
    compare_days: int = 7
) -> dict:
    compare_start = target_date - timedelta(days=compare_days)

    # Target date - sum all revenue
    target = await get_daily_revenue(session, target_date)

    # Previous period - sum per day, then average those daily totals
    result = await session.execute(
        select(
            DailySale.sale_date,
            func.sum(DailySale.revenue).label("daily_revenue"),
            func.sum(DailySale.orders).label("daily_orders")
        )
        .where(
            DailySale.sale_date.between(
                compare_start,
                target_date - timedelta(days=1)
            )
        )
        .group_by(DailySale.sale_date)
    )
    rows = result.fetchall()

    if not rows:
        return {"error": "No comparison data available"}

    avg_revenue = float(sum(r.daily_revenue for r in rows)) / len(rows)
    avg_orders = float(sum(r.daily_orders for r in rows)) / len(rows)

    target_revenue = float(target["total_revenue"])
    pct_change = (
        ((target_revenue - avg_revenue) / avg_revenue * 100)
        if avg_revenue > 0 else 0
    )

    return {
        "target_date": str(target_date),
        "target_revenue": target_revenue,
        "target_orders": target["total_orders"],
        "avg_revenue_prev_7d": round(avg_revenue, 2),
        "pct_change": round(pct_change, 2),
        "is_drop": pct_change < -5
    }


async def get_revenue_by_product(
    session: AsyncSession,
    target_date: date
) -> list[dict]:
    """Get revenue breakdown by product for a specific date"""
    result = await session.execute(
        select(
            Product.name,
            func.sum(DailySale.revenue).label("revenue"),
            func.sum(DailySale.units_sold).label("units_sold"),
            func.sum(DailySale.orders).label("orders")
        )
        .join(Product, DailySale.product_id == Product.id)
        .where(DailySale.sale_date == target_date)
        .group_by(Product.name)
        .order_by(func.sum(DailySale.revenue).desc())
    )
    rows = result.fetchall()
    return [
        {
            "product": r.name,
            "revenue": float(r.revenue or 0),
            "units_sold": int(r.units_sold or 0),
            "orders": int(r.orders or 0)
        }
        for r in rows
    ]


async def get_revenue_by_region(
    session: AsyncSession,
    target_date: date
) -> list[dict]:
    """Get revenue breakdown by region"""
    result = await session.execute(
        select(
            DailySale.region,
            func.sum(DailySale.revenue).label("revenue"),
            func.sum(DailySale.orders).label("orders")
        )
        .where(DailySale.sale_date == target_date)
        .group_by(DailySale.region)
        .order_by(func.sum(DailySale.revenue).asc())
    )
    rows = result.fetchall()
    return [
        {
            "region": r.region,
            "revenue": float(r.revenue or 0),
            "orders": int(r.orders or 0)
        }
        for r in rows
    ]