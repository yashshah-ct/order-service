import json
import aio_pika
from aio_pika import Channel, Connection, ExchangeType

from app.core.config import settings


async def get_connection() -> Connection:
    return await aio_pika.connect_robust(settings.rabbitmq_url)


async def get_channel(connection: Connection) -> Channel:
    return await connection.channel()


async def ensure_order_exchange(channel: Channel) -> None:
    await channel.declare_exchange("order.events", ExchangeType.TOPIC, durable=True)


async def publish_order_created(channel: Channel, order_id: str, user_id: str, total_cents: int) -> None:
    await channel.set_qos(prefetch_count=1)
    await ensure_order_exchange(channel)
    exchange = await channel.declare_exchange("order.events", ExchangeType.TOPIC, durable=True)
    message_body = json.dumps({
        "order_id": order_id,
        "user_id": user_id,
        "total_cents": total_cents,
    }).encode()
    message = aio_pika.Message(
        body=message_body,
        delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        content_type="application/json",
    )
    await exchange.publish(message, routing_key="order.created")


async def consume_user_created(channel: Channel, handler):
    exchange = await channel.declare_exchange("user.events", ExchangeType.TOPIC, durable=True)
    queue = await channel.declare_queue("order_service_user_created", durable=True)
    await queue.bind(exchange, routing_key="user.created")
    await channel.set_qos(prefetch_count=1)
    await queue.consume(handler)
