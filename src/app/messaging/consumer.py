import json
import asyncio
from aio_pika import IncomingMessage

from app.db.session import async_session_factory
from sqlalchemy import text


async def handle_user_created(message: IncomingMessage):
    try:
        body = json.loads(message.body.decode())
        user_id = body.get("user_id")
        email = body.get("email", "")
        full_name = body.get("full_name", "")
        if not user_id:
            await message.nack(requeue=False)
            return
        async with async_session_factory() as session:
            await session.execute(
                text(
                    "INSERT INTO user_sync (user_id, email, full_name) VALUES (:uid, :email, :fn) "
                    "ON CONFLICT (user_id) DO UPDATE SET email = :email, full_name = :fn"
                ),
                {"uid": user_id, "email": email, "fn": full_name},
            )
            await session.commit()
        await message.ack()
    except Exception:
        await asyncio.sleep(2)
        await message.nack(requeue=True)
