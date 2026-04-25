import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_health_endpoint():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "env" in data


@pytest.mark.asyncio
async def test_incidents_endpoint():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.get("/api/v1/incidents")

    assert response.status_code == 200
    data = response.json()
    assert "incidents" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_investigate_missing_body():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/v1/investigate",
            json={}
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_investigate_invalid_date():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/v1/investigate",
            json={
                "query": "Why did sales drop?",
                "target_date": "not-a-date"
            }
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_session_not_found():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.get(
            "/api/v1/session/nonexistent-session-id"
        )

    assert response.status_code == 404