import json
import logging

import pika

from app.core.config import settings

logger = logging.getLogger(__name__)


def get_rabbitmq_connection() -> pika.BlockingConnection:
    """Create a new blocking connection to RabbitMQ."""
    credentials = pika.PlainCredentials(
        settings.rabbitmq_user, settings.rabbitmq_password
    )
    parameters = pika.ConnectionParameters(
        host=settings.rabbitmq_host,
        port=settings.rabbitmq_port,
        virtual_host=settings.rabbitmq_vhost,
        credentials=credentials,
        heartbeat=600,
        blocked_connection_timeout=300,
    )
    return pika.BlockingConnection(parameters)


def publish_correction_task(essay_id: str) -> None:
    """Publish an essay correction task to the RabbitMQ queue.

    The message is a JSON object with the essay_id. The worker will pick it up
    and run the full competency evaluation cascade (C2 → C1, C3, C4, C5).
    """
    connection = get_rabbitmq_connection()
    try:
        channel = connection.channel()
        channel.queue_declare(queue=settings.correction_queue, durable=True)

        message = json.dumps({'essay_id': essay_id})
        channel.basic_publish(
            exchange='',
            routing_key=settings.correction_queue,
            body=message,
            properties=pika.BasicProperties(
                delivery_mode=pika.DeliveryMode.Persistent,
                content_type='application/json',
            ),
        )
        logger.info('Published correction task for essay %s', essay_id)
    finally:
        connection.close()
