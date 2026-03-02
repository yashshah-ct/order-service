import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order
from app.schemas.order import OrderCreate


async def create_order(db: AsyncSession, user_id: str, data: OrderCreate) -> Order:
    order = Order(
        id=str(uuid.uuid4()),
        user_id=user_id,
        total_cents=data.total_cents,
        status="pending",
    )
    db.add(order)
    await db.flush()
    await db.refresh(order)
    return order


async def get_order_by_id(db: AsyncSession, order_id: str) -> Order | None:
    result = await db.execute(select(Order).where(Order.id == order_id))
    return result.scalars().first()


async def get_orders_by_user_id(db: AsyncSession, user_id: str) -> list[Order]:
    result = await db.execute(select(Order).where(Order.user_id == user_id).order_by(Order.created_at.desc()))
    return list(result.scalars().all())
