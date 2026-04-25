import pytest
from datetime import date
from unittest.mock import AsyncMock, MagicMock
from app.tools.support_tools import get_ticket_volume


@pytest.mark.asyncio
async def test_ticket_spike_detected():
    mock_session = AsyncMock()

    # Target date: 18 tickets
    # Previous avg: 3.4 tickets
    mock_session.execute = AsyncMock(side_effect=[
        MagicMock(scalar=MagicMock(return_value=18)),
        MagicMock(scalar=MagicMock(return_value=24))
    ])

    result = await get_ticket_volume(
        mock_session, date(2025, 4, 5)
    )

    assert result["ticket_count"] == 18
    assert result["is_spike"] == True
    assert result["pct_change"] > 50


@pytest.mark.asyncio
async def test_no_spike_on_normal_day():
    mock_session = AsyncMock()

    mock_session.execute = AsyncMock(side_effect=[
        MagicMock(scalar=MagicMock(return_value=3)),
        MagicMock(scalar=MagicMock(return_value=21))
    ])

    result = await get_ticket_volume(
        mock_session, date(2025, 4, 3)
    )

    assert result["is_spike"] == False