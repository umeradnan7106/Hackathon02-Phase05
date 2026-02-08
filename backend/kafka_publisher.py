# T099-T102: Kafka Event Publisher
# Publishes domain events to Kafka/Redpanda for microservices to consume

import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from aiokafka import AIOKafkaProducer
from aiokafka.errors import KafkaError
import logging

logger = logging.getLogger(__name__)

# Kafka broker address (from environment or default)
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")

# Topic for all task-related events
TASK_EVENTS_TOPIC = "task-events"


class KafkaPublisher:
    """
    Event publisher for task domain events.

    Publishes events to Kafka with idempotency guarantees using event_id.
    All events follow CloudEvents specification format.
    """

    def __init__(self):
        self.producer: Optional[AIOKafkaProducer] = None
        self._initialized = False

    async def initialize(self):
        """Initialize Kafka producer connection."""
        if self._initialized:
            return

        try:
            self.producer = AIOKafkaProducer(
                bootstrap_servers=KAFKA_BROKER,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                # Idempotency settings
                enable_idempotence=True,
                acks='all',
                retries=5,
                max_in_flight_requests_per_connection=1,
            )
            await self.producer.start()
            self._initialized = True
            logger.info(f"Kafka producer initialized: {KAFKA_BROKER}")
        except KafkaError as e:
            logger.error(f"Failed to initialize Kafka producer: {e}")
            # Don't fail the application if Kafka is unavailable
            # Events will be logged but not published

    async def close(self):
        """Close Kafka producer connection."""
        if self.producer:
            await self.producer.stop()
            self._initialized = False
            logger.info("Kafka producer closed")

    async def publish_event(
        self,
        event_type: str,
        task_id: int,
        user_id: str,
        event_data: Dict[str, Any],
        event_id: Optional[str] = None
    ) -> bool:
        """
        Publish a task event to Kafka.

        Args:
            event_type: Type of event (task.created, task.completed, task.updated, task.deleted)
            task_id: ID of the task
            user_id: ID of the user who triggered the event
            event_data: Additional event data (task details, changes, etc.)
            event_id: Optional unique event ID (generated if not provided)

        Returns:
            bool: True if event published successfully, False otherwise
        """
        if not self._initialized:
            await self.initialize()

        if not self.producer:
            logger.warning(f"Kafka producer not available. Event not published: {event_type}")
            return False

        # Generate unique event ID for idempotency
        if not event_id:
            event_id = str(uuid.uuid4())

        # CloudEvents format
        event = {
            "specversion": "1.0",
            "id": event_id,
            "source": "todo-backend",
            "type": event_type,
            "datacontenttype": "application/json",
            "time": datetime.utcnow().isoformat() + "Z",
            "data": {
                "task_id": task_id,
                "user_id": user_id,
                **event_data
            }
        }

        try:
            # Use task_id as partition key for ordering guarantees
            key = f"task-{task_id}"

            # Send event to Kafka
            await self.producer.send_and_wait(
                TASK_EVENTS_TOPIC,
                value=event,
                key=key
            )

            logger.info(f"Event published: {event_type} for task {task_id} (event_id: {event_id})")
            return True

        except KafkaError as e:
            logger.error(f"Failed to publish event {event_type}: {e}")
            return False


# Singleton instance
_kafka_publisher: Optional[KafkaPublisher] = None


def get_kafka_publisher() -> KafkaPublisher:
    """Get or create the global Kafka publisher instance."""
    global _kafka_publisher
    if _kafka_publisher is None:
        _kafka_publisher = KafkaPublisher()
    return _kafka_publisher


# Helper functions for common event types

async def publish_task_created(task_id: int, user_id: str, task_data: Dict[str, Any]) -> bool:
    """Publish task.created event."""
    publisher = get_kafka_publisher()
    return await publisher.publish_event(
        event_type="task.created",
        task_id=task_id,
        user_id=user_id,
        event_data={"task": task_data}
    )


async def publish_task_completed(
    task_id: int,
    user_id: str,
    task_data: Dict[str, Any],
    recurring_enabled: bool = False
) -> bool:
    """Publish task.completed event."""
    publisher = get_kafka_publisher()
    return await publisher.publish_event(
        event_type="task.completed",
        task_id=task_id,
        user_id=user_id,
        event_data={
            "task": task_data,
            "recurring_enabled": recurring_enabled
        }
    )


async def publish_task_updated(
    task_id: int,
    user_id: str,
    old_data: Dict[str, Any],
    new_data: Dict[str, Any],
    changes: Dict[str, Any]
) -> bool:
    """Publish task.updated event."""
    publisher = get_kafka_publisher()
    return await publisher.publish_event(
        event_type="task.updated",
        task_id=task_id,
        user_id=user_id,
        event_data={
            "old": old_data,
            "new": new_data,
            "changes": changes
        }
    )


async def publish_task_deleted(task_id: int, user_id: str, task_data: Dict[str, Any]) -> bool:
    """Publish task.deleted event."""
    publisher = get_kafka_publisher()
    return await publisher.publish_event(
        event_type="task.deleted",
        task_id=task_id,
        user_id=user_id,
        event_data={"task": task_data}
    )


async def publish_reminder_due(reminder_id: int, task_id: int, user_id: str, reminder_data: Dict[str, Any]) -> bool:
    """Publish reminder.due event."""
    publisher = get_kafka_publisher()
    return await publisher.publish_event(
        event_type="reminder.due",
        task_id=task_id,
        user_id=user_id,
        event_data={
            "reminder_id": reminder_id,
            "reminder": reminder_data
        }
    )
