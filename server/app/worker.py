"""
Correction worker — consumes essay correction tasks from RabbitMQ.

This process runs independently of the FastAPI server. It listens to the
``essay_corrections`` queue, picks one message at a time, runs the full
competency evaluation cascade (C2-priority), persists the scores in the
database, and marks the essay as CORRECTED.

Usage:
    python -m app.worker
"""

import json
import logging
import sys
import time
from typing import TYPE_CHECKING

import pika

from app.core.config import settings
from app.core.rabbitmq import get_rabbitmq_connection
from app.db.session import SessionLocal
from app.models.enums import EssayStatus
from app.repositories.essay_repository import EssayRepository
from app.services.competency_service import CompetencyService

if TYPE_CHECKING:
    from app.rag.retriever import Retriever

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    stream=sys.stdout,
)
logger = logging.getLogger('correction_worker')

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 10

# Built once at startup (loads the embedding model lazily on first use) and
# reused across messages. None when RAG is disabled or its backend is down.
_retriever: 'Retriever | None' = None


def process_correction(essay_id: str) -> None:
    """Run the full competency cascade for a single essay and persist results."""
    db = SessionLocal()
    try:
        repo = EssayRepository(db)
        essay = repo.get_by_id(essay_id)

        if not essay:
            logger.warning('Essay %s not found, skipping.', essay_id)
            return

        if essay.status == EssayStatus.CORRECTED:
            logger.info('Essay %s already corrected, skipping.', essay_id)
            return

        logger.info('Starting correction for essay %s', essay_id)

        service = CompetencyService(db=db, retriever=_retriever)
        payload = service._build_payload_from_essay(essay.id)
        service.evaluate_all(payload)

        repo.update_status(essay, EssayStatus.CORRECTED)
        logger.info('Essay %s corrected successfully.', essay_id)
    except Exception:
        logger.exception('Failed to correct essay %s', essay_id)
        raise
    finally:
        db.close()


def on_message(
    channel: pika.channel.Channel,
    method: pika.spec.Basic.Deliver,
    properties: pika.spec.BasicProperties,
    body: bytes,
) -> None:
    """Callback invoked for each message consumed from the queue."""
    try:
        data = json.loads(body)
        essay_id = data.get('essay_id')
        if not essay_id:
            logger.error('Message missing essay_id: %s', body)
            channel.basic_ack(delivery_tag=method.delivery_tag)
            return

        process_correction(essay_id)
        channel.basic_ack(delivery_tag=method.delivery_tag)
    except Exception:
        headers = properties.headers or {}
        retry_count = headers.get('x-retry-count', 0)

        if retry_count >= MAX_RETRIES:
            logger.error(
                'Max retries (%d) reached for essay, discarding message: %s',
                MAX_RETRIES,
                body,
            )
            channel.basic_ack(delivery_tag=method.delivery_tag)
            return

        retry_count += 1
        logger.warning(
            'Retry %d/%d for message in %ds: %s',
            retry_count,
            MAX_RETRIES,
            RETRY_DELAY_SECONDS,
            body,
        )
        time.sleep(RETRY_DELAY_SECONDS)

        channel.basic_ack(delivery_tag=method.delivery_tag)
        channel.basic_publish(
            exchange='',
            routing_key=settings.correction_queue,
            body=body,
            properties=pika.BasicProperties(
                delivery_mode=pika.DeliveryMode.Persistent,
                content_type='application/json',
                headers={'x-retry-count': retry_count},
            ),
        )


def main() -> None:
    """Start the correction worker and begin consuming messages."""
    global _retriever
    if settings.rag_enabled:
        from app.rag.factory import build_retriever

        _retriever = build_retriever()
        logger.info(
            'RAG %s.',
            'enabled'
            if _retriever
            else 'requested but unavailable (grading without it)',
        )

    logger.info(
        'Connecting to RabbitMQ at %s:%s',
        settings.rabbitmq_host,
        settings.rabbitmq_port,
    )
    connection = get_rabbitmq_connection()
    channel = connection.channel()
    channel.queue_declare(queue=settings.correction_queue, durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(
        queue=settings.correction_queue,
        on_message_callback=on_message,
    )
    logger.info(
        'Correction worker started. Waiting for messages on queue "%s"...',
        settings.correction_queue,
    )

    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        logger.info('Worker interrupted, shutting down.')
        channel.stop_consuming()
    finally:
        connection.close()


if __name__ == '__main__':
    main()
