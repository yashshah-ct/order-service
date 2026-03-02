import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_order_requires_auth(client: AsyncClient):
    response = await client.post("/orders", json={"total_cents": 1000})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_orders_no_auth(client: AsyncClient):
    response = await client.get("/orders?user_id=some-user-id")
    assert response.status_code == 200
    assert response.json() == []
