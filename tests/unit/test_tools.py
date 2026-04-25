import pytest
from datetime import date
from unittest.mock import AsyncMock, MagicMock
from app.tools.sales_tools import compare_revenue


@pytest.mark.asyncio
async def test_compare_revenue_detects_drop():
    """Test that compare_revenue correctly identifies a drop"""
    mock_session = AsyncMock()

    # Mock daily revenue result
    mock_daily = MagicMock()
    mock_daily.total_revenue = 224527.70
    mock_daily.total_orders = 1649
    mock_daily.total_units = 2000
    mock_daily.total_returns = 50

    # Mock comparison rows
    mock_row = MagicMock()
    mock_row.daily_revenue = 252239.69
    mock_row.daily_orders = 1900

    mock_session.execute = AsyncMock(
        side_effect=[
            MagicMock(fetchone=MagicMock(return_value=mock_daily)),
            MagicMock(fetchall=MagicMock(return_value=[mock_row] * 7))
        ]
    )

    result = await compare_revenue(mock_session, date(2025, 4, 5))

    assert result["is_drop"] == True
    assert result["pct_change"] < 0


@pytest.mark.asyncio
async def test_compare_revenue_no_drop():
    """Test normal day shows no drop"""
    mock_session = AsyncMock()

    mock_daily = MagicMock()
    mock_daily.total_revenue = 260000.00
    mock_daily.total_orders = 1900
    mock_daily.total_units = 2100
    mock_daily.total_returns = 40

    mock_row = MagicMock()
    mock_row.daily_revenue = 252000.00
    mock_row.daily_orders = 1850

    mock_session.execute = AsyncMock(
        side_effect=[
            MagicMock(fetchone=MagicMock(return_value=mock_daily)),
            MagicMock(fetchall=MagicMock(return_value=[mock_row] * 7))
        ]
    )

    result = await compare_revenue(mock_session, date(2025, 4, 3))
    assert result["is_drop"] == False


def test_settings_loads():
    """Test settings loads from env"""
    from app.core.config import get_settings
    settings = get_settings()
    assert settings.APP_ENV is not None
    assert settings.DATABASE_URL is not None


def test_settings_singleton():
    """Test lru_cache returns same instance"""
    from app.core.config import get_settings
    s1 = get_settings()
    s2 = get_settings()
    assert s1 is s2