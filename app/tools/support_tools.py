from datetime import date, timedelta
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import SupportTicket


async def get_ticket_volume(
    session: AsyncSession,
    target_date: date,
    compare_days: int = 7
) -> dict:
    """Compare ticket volume on target date vs previous average"""
    # Target date count
    result = await session.execute(
        select(func.count(SupportTicket.id))
        .where(SupportTicket.ticket_date == target_date)
    )
    target_count = result.scalar() or 0

    # Previous period average
    compare_start = target_date - timedelta(days=compare_days)
    result = await session.execute(
        select(func.count(SupportTicket.id))
        .where(
            SupportTicket.ticket_date.between(
                compare_start,
                target_date - timedelta(days=1)
            )
        )
    )
    prev_total = result.scalar() or 0
    prev_avg = prev_total / compare_days if compare_days > 0 else 0

    pct_change = (
        ((target_count - prev_avg) / prev_avg * 100)
        if prev_avg > 0 else 0
    )

    return {
        "date": str(target_date),
        "ticket_count": target_count,
        "prev_7d_avg": round(prev_avg, 1),
        "pct_change": round(pct_change, 2),
        "is_spike": pct_change > 50
    }


async def get_issue_breakdown(
    session: AsyncSession,
    target_date: date
) -> list[dict]:
    """Get breakdown of issue types for a date"""
    result = await session.execute(
        select(
            SupportTicket.issue_type,
            SupportTicket.sentiment,
            func.count(SupportTicket.id).label("count")
        )
        .where(SupportTicket.ticket_date == target_date)
        .group_by(SupportTicket.issue_type, SupportTicket.sentiment)
        .order_by(func.count(SupportTicket.id).desc())
    )
    rows = result.fetchall()
    return [
        {
            "issue_type": r.issue_type,
            "sentiment": r.sentiment,
            "count": r.count
        }
        for r in rows
    ]


async def get_sentiment_summary(
    session: AsyncSession,
    target_date: date
) -> dict:
    """Get sentiment distribution for a date"""
    result = await session.execute(
        select(
            SupportTicket.sentiment,
            func.count(SupportTicket.id).label("count")
        )
        .where(SupportTicket.ticket_date == target_date)
        .group_by(SupportTicket.sentiment)
    )
    rows = result.fetchall()
    total = sum(r.count for r in rows)
    return {
        "total_tickets": total,
        "breakdown": {
            r.sentiment: {
                "count": r.count,
                "pct": round(r.count / total * 100, 1) if total > 0 else 0
            }
            for r in rows
        },
        "dominant_sentiment": (
            max(rows, key=lambda r: r.count).sentiment
            if rows else "unknown"
        )
    }