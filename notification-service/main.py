# T110-T126: Notification Service
# Microservice that sends reminders when they're due

import os
import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, Any
from fastapi import FastAPI
from aiokafka import AIOKafkaConsumer
from aiokafka.errors import KafkaError
import httpx
from sqlmodel import Session, create_engine, select
from sqlalchemy import Column, Integer, String, Boolean, TIMESTAMP, UUID as PGUUID, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Environment variables
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost/todo")

# Database engine
engine = create_engine(DATABASE_URL)

# FastAPI app
app = FastAPI(title="Notification Service", version="1.0.0")

# Kafka consumer
consumer: AIOKafkaConsumer = None


# ==================== Database Models ====================

from sqlmodel import SQLModel, Field

class Reminder(SQLModel, table=True):
    __tablename__ = "reminders"

    id: int = Field(primary_key=True)
    task_id: int
    user_id: str
    remind_at: datetime
    sent: bool = False
    sent_at: datetime = None
    notification_method: str = "console"
    created_at: datetime


# ==================== Kafka Event Consumer ====================

async def start_kafka_consumer():
    """Start Kafka consumer for task events."""
    global consumer

    try:
        consumer = AIOKafkaConsumer(
            'task-events',
            bootstrap_servers=KAFKA_BROKER,
            group_id='notification-service',
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            auto_offset_reset='earliest',
            enable_auto_commit=True,
        )
        await consumer.start()
        logger.info(f"Kafka consumer started: {KAFKA_BROKER}")

        # Start consuming events
        asyncio.create_task(consume_events())

    except KafkaError as e:
        logger.error(f"Failed to start Kafka consumer: {e}")


async def consume_events():
    """Consume task events from Kafka."""
    try:
        async for message in consumer:
            event = message.value
            event_type = event.get('type')

            logger.info(f"Received event: {event_type}")

            # We don't process task events directly - we check reminders periodically
            # But we log them for audit purposes

    except Exception as e:
        logger.error(f"Error consuming events: {e}")


async def stop_kafka_consumer():
    """Stop Kafka consumer."""
    if consumer:
        await consumer.stop()
        logger.info("Kafka consumer stopped")


# ==================== Reminder Checker ====================

async def check_and_send_reminders():
    """
    Periodically check for due reminders and send notifications.
    Runs every 60 seconds.
    """
    while True:
        try:
            with Session(engine) as session:
                # Find reminders that are due and not yet sent
                now = datetime.utcnow()
                statement = select(Reminder).where(
                    Reminder.sent == False,
                    Reminder.remind_at <= now
                )
                reminders = session.exec(statement).all()

                for reminder in reminders:
                    # Send notification
                    success = await send_notification(reminder)

                    if success:
                        # Mark as sent
                        reminder.sent = True
                        reminder.sent_at = datetime.utcnow()
                        session.add(reminder)
                        session.commit()
                        logger.info(f"Reminder {reminder.id} sent for task {reminder.task_id}")
                    else:
                        logger.error(f"Failed to send reminder {reminder.id}")

        except Exception as e:
            logger.error(f"Error checking reminders: {e}")

        # Check every 60 seconds
        await asyncio.sleep(60)


async def send_notification(reminder: Reminder) -> bool:
    """
    Send notification for a reminder.

    Currently supports console logging only.
    Future: Email, push notifications, SMS, etc.

    Args:
        reminder: Reminder object to send

    Returns:
        bool: True if sent successfully
    """
    try:
        method = reminder.notification_method

        if method == "console":
            # Console notification (development mode)
            logger.info(f"""
            ============================================
            🔔 REMINDER NOTIFICATION
            ============================================
            Task ID: {reminder.task_id}
            User ID: {reminder.user_id}
            Time: {datetime.utcnow().isoformat()}
            ============================================
            """)
            return True

        elif method == "email":
            # Email notification (not implemented yet)
            logger.warning(f"Email notifications not implemented yet: {reminder.id}")
            return False

        elif method == "push":
            # Push notification (not implemented yet)
            logger.warning(f"Push notifications not implemented yet: {reminder.id}")
            return False

        else:
            logger.error(f"Unknown notification method: {method}")
            return False

    except Exception as e:
        logger.error(f"Error sending notification: {e}")
        return False


# ==================== FastAPI Endpoints ====================

@app.get("/health")
async def health_check():
    """Health check endpoint for Kubernetes/Docker."""
    return {
        "status": "healthy",
        "service": "notification-service",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/metrics")
async def metrics():
    """Metrics endpoint for monitoring."""
    with Session(engine) as session:
        total_reminders = session.exec(select(func.count(Reminder.id))).one()
        sent_reminders = session.exec(
            select(func.count(Reminder.id)).where(Reminder.sent == True)
        ).one()
        pending_reminders = session.exec(
            select(func.count(Reminder.id)).where(Reminder.sent == False)
        ).one()

    return {
        "total_reminders": total_reminders,
        "sent_reminders": sent_reminders,
        "pending_reminders": pending_reminders,
        "timestamp": datetime.utcnow().isoformat()
    }


# ==================== Startup/Shutdown ====================

@app.on_event("startup")
async def startup_event():
    """Start Kafka consumer and reminder checker on startup."""
    logger.info("Starting Notification Service...")
    await start_kafka_consumer()
    asyncio.create_task(check_and_send_reminders())
    logger.info("Notification Service started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Stop Kafka consumer on shutdown."""
    logger.info("Stopping Notification Service...")
    await stop_kafka_consumer()
    logger.info("Notification Service stopped")


# ==================== Main ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
