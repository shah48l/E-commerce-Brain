from datetime import date, timedelta
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Campaign


async def get_active_campaigns(session: AsyncSession) -> list[dict]:
    """Get all currently active campaigns"""
    result = await session.execute(
        select(Campaign).where(Campaign.status == "active")
    )
    campaigns = result.scalars().all()
    return [_campaign_to_dict(c) for c in campaigns]


async def get_paused_campaigns(
    session: AsyncSession,
    target_date: date
) -> list[dict]:
    """Get campaigns that are paused (relevant to drop date)"""
    result = await session.execute(
        select(Campaign).where(
            Campaign.status == "paused",
            Campaign.start_date <= target_date,
            (Campaign.end_date >= target_date) | (Campaign.end_date == None)
        )
    )
    campaigns = result.scalars().all()
    return [_campaign_to_dict(c) for c in campaigns]


async def get_campaign_performance_summary(
    session: AsyncSession
) -> dict:
    """Aggregate campaign performance metrics"""
    result = await session.execute(
        select(
            Campaign.channel,
            Campaign.status,
            func.count(Campaign.id).label("count"),
            func.sum(Campaign.spend).label("total_spend"),
            func.sum(Campaign.conversions).label("total_conversions"),
            func.sum(Campaign.clicks).label("total_clicks")
        )
        .group_by(Campaign.channel, Campaign.status)
    )
    rows = result.fetchall()
    return {
        "by_channel": [
            {
                "channel": r.channel,
                "status": r.status,
                "count": r.count,
                "total_spend": float(r.total_spend or 0),
                "total_conversions": int(r.total_conversions or 0),
                "total_clicks": int(r.total_clicks or 0)
            }
            for r in rows
        ]
    }


def _campaign_to_dict(c: Campaign) -> dict:
    ctr = (c.clicks / c.impressions * 100) if c.impressions > 0 else 0
    cvr = (c.conversions / c.clicks * 100) if c.clicks > 0 else 0
    return {
        "id": c.id,
        "name": c.name,
        "channel": c.channel,
        "status": c.status,
        "budget": float(c.budget),
        "spend": float(c.spend),
        "budget_utilization": round(float(c.spend) / float(c.budget) * 100, 1),
        "impressions": c.impressions,
        "clicks": c.clicks,
        "conversions": c.conversions,
        "ctr": round(ctr, 2),
        "cvr": round(cvr, 2)
    }