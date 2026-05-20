import json
import logging
import ssl

import pika

from app.core.config import settings

logger = logging.getLogger(__name__)

_AMQPS_PORT = 5671


def get_rabbitmq_connection() -> pika.BlockingConnection:
    """Create a new blocking connection to RabbitMQ.

    Automatically enables TLS when the configured port is 5671 (AMQPS),
    which is required by CloudAMQP and other managed brokers in production.
    """
    credentials = pika.PlainCredentials(
        settings.rabbitmq_user, settings.rabbitmq_password
    )

    ssl_options = None
    if settings.rabbitmq_port == _AMQPS_PORT:
        ssl_context = ssl.create_default_context()
        ssl_options = pika.SSLOptions(ssl_context, settings.rabbitmq_host)

    parameters = pika.ConnectionParameters(
        host=settings.rabbitmq_host,
        port=settings.rabbitmq_port,
        virtual_host=settings.rabbitmq_vhost,
        credentials=credentials,
        ssl_options=ssl_options,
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
