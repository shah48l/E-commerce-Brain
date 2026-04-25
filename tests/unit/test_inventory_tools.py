import pytest
from unittest.mock import AsyncMock, MagicMock
from app.tools.inventory_tools import get_low_stock_products


@pytest.mark.asyncio
async def test_get_low_stock_returns_critical_products():
    mock_session = AsyncMock()

    mock_product = MagicMock()
    mock_product.id = 1
    mock_product.name = "Wireless Headphones Pro"
    mock_product.sku = "ELEC-001"
    mock_product.category = "Electronics"
    mock_product.stock_level = 2
    mock_product.reorder_point = 50
    mock_product.is_critical = True

    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = [mock_product]
    mock_session.execute = AsyncMock(return_value=mock_result)

    result = await get_low_stock_products(mock_session, threshold=20)

    assert len(result) == 1
    assert result[0]["sku"] == "ELEC-001"
    assert result[0]["is_critical"] == True


@pytest.mark.asyncio
async def test_get_low_stock_empty_when_all_stocked():
    mock_session = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    mock_session.execute = AsyncMock(return_value=mock_result)

    result = await get_low_stock_products(mock_session, threshold=20)
    assert result == []