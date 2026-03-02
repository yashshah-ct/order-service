from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.order import OrderCreate, OrderResponse
from app.services.order_service import create_order, get_order_by_id, get_orders_by_user_id
from app.services.jwt_service import verify_token
from app.messaging.rabbitmq import publish_order_created, get_connection, get_channel

router = APIRouter(prefix="/orders", tags=["orders"])


async def get_current_user_id(authorization: str | None = Header(None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization")
    token = authorization.split(" ", 1)[1]
    user_id = await verify_token(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user_id


@router.post("", response_model=OrderResponse)
async def create_order_endpoint(
    data: OrderCreate,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    order = await create_order(db, user_id, data)
    await db.commit()
    conn = await get_connection()
    channel = await get_channel(conn)
    await publish_order_created(channel, order.id, order.user_id, order.total_cents)
    await channel.close()
    await conn.close()
    return OrderResponse(
        id=order.id,
        user_id=order.user_id,
        total_cents=order.total_cents,
        status=order.status,
        created_at=order.created_at.isoformat(),
    )


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    order = await get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return OrderResponse(
        id=order.id,
        user_id=order.user_id,
        total_cents=order.total_cents,
        status=order.status,
        created_at=order.created_at.isoformat(),
    )


@router.get("", response_model=list[OrderResponse])
async def list_orders(
    user_id: str = Query(..., alias="user_id"),
    db: AsyncSession = Depends(get_db),
):
    orders = await get_orders_by_user_id(db, user_id)
    return [
        OrderResponse(
            id=o.id,
            user_id=o.user_id,
            total_cents=o.total_cents,
            status=o.status,
            created_at=o.created_at.isoformat(),
        )
        for o in orders
    ]
