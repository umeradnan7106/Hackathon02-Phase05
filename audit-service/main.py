# T149-T163: Audit Service
# Microservice that logs all task events to audit_log table

import os
import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import FastAPI
from aiokafka import AIOKafkaConsumer
from aiokafka.errors import KafkaError
from sqlmodel import Session, create_engine, select, Field, SQLModel, Column
from sqlalchemy.dialects.postgresql import JSONB, UUID
from uuid import UUID as PyUUID

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Environment variables
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost/todo")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

# Database engine
engine = create_engine(DATABASE_URL)

# FastAPI app
app = FastAPI(title="Audit Service", version="1.0.0")

# Kafka consumer
consumer: AIOKafkaConsumer = None

# In-memory cache for processed event IDs (for idempotency)
# In production, use Redis for distributed systems
processed_events = set()


# ==================== Database Models ====================

class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_log"

    id: Optional[int] = Field(default=None, primary_key=True)
    event_id: str = Field(index=True, unique=True)  # For idempotency
    event_type: str = Field(index=True)
    user_id: str
    task_id: Optional[int] = None
    event_data: Optional[Dict] = Field(default=None, sa_column=Column(JSONB))
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ==================== Kafka Event Consumer ====================

async def start_kafka_consumer():
    """Start Kafka consumer for task events."""
    global consumer

    try:
        consumer = AIOKafkaConsumer(
            'task-events',
            bootstrap_servers=KAFKA_BROKER,
            group_id='audit-service',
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
    """Consume task events from Kafka and write to audit log."""
    try:
        async for message in consumer:
            event = message.value
            event_type = event.get('type')
            event_id = event.get('id')

            logger.info(f"Received event: {event_type} (id: {event_id})")

            # Process all event types
            await log_event_to_audit(event)

    except Exception as e:
        logger.error(f"Error consuming events: {e}")


async def stop_kafka_consumer():
    """Stop Kafka consumer."""
    if consumer:
        await consumer.stop()
        logger.info("Kafka consumer stopped")


# ==================== Event Handlers ====================

async def log_event_to_audit(event: Dict[str, Any]):
    """
    Write event to audit_log table.

    Idempotency: Uses event_id as unique constraint to prevent duplicate logs.

    Args:
        event: CloudEvents format event
    """
    try:
        event_id = event.get('id')
        event_type = event.get('type')
        data = event.get('data', {})
        user_id = data.get('user_id')
        task_id = data.get('task_id')

        # Check if event already processed (idempotency)
        if event_id in processed_events:
            logger.info(f"Event {event_id} already processed, skipping")
            return

        # Write to database
        with Session(engine) as session:
            # Check if event_id already exists in database (race condition protection)
            existing = session.exec(
                select(AuditLog).where(AuditLog.event_id == event_id)
            ).first()

            if existing:
                logger.info(f"Event {event_id} already in database, skipping")
                processed_events.add(event_id)
                return

            # Create audit log entry
            audit_entry = AuditLog(
                event_id=event_id,
                event_type=event_type,
                user_id=user_id,
                task_id=task_id,
                event_data=data,
                timestamp=datetime.utcnow(),
            )
            session.add(audit_entry)
            session.commit()
            session.refresh(audit_entry)

            # Add to processed set
            processed_events.add(event_id)

            logger.info(f"Logged event {event_id} to audit_log (entry {audit_entry.id})")

    except Exception as e:
        logger.error(f"Error logging event to audit: {e}")


# ==================== FastAPI Endpoints ====================

@app.get("/health")
async def health_check():
    """Health check endpoint for Kubernetes/Docker."""
    return {
        "status": "healthy",
        "service": "audit-service",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/metrics")
async def metrics():
    """Metrics endpoint for monitoring."""
    with Session(engine) as session:
        from sqlalchemy import func

        total_events = session.exec(select(func.count(AuditLog.id))).one()

        # Count by event type
        event_counts = {}
        event_types = session.exec(
            select(AuditLog.event_type, func.count(AuditLog.id))
            .group_by(AuditLog.event_type)
        ).all()

        for event_type, count in event_types:
            event_counts[event_type] = count

    return {
        "total_events_logged": total_events,
        "events_by_type": event_counts,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/audit/{task_id}")
async def get_task_audit_trail(task_id: int):
    """
    Get audit trail for a specific task.

    Args:
        task_id: Task ID to get audit trail for

    Returns:
        List of audit log entries for the task
    """
    with Session(engine) as session:
        entries = session.exec(
            select(AuditLog)
            .where(AuditLog.task_id == task_id)
            .order_by(AuditLog.timestamp.desc())
        ).all()

        return {
            "task_id": task_id,
            "audit_entries": [
                {
                    "id": entry.id,
                    "event_id": entry.event_id,
                    "event_type": entry.event_type,
                    "user_id": entry.user_id,
                    "event_data": entry.event_data,
                    "timestamp": entry.timestamp.isoformat(),
                }
                for entry in entries
            ],
            "total_entries": len(entries),
        }


# ==================== Startup/Shutdown ====================

@app.on_event("startup")
async def startup_event():
    """Start Kafka consumer on startup."""
    logger.info("Starting Audit Service...")
    await start_kafka_consumer()
    logger.info("Audit Service started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Stop Kafka consumer on shutdown."""
    logger.info("Stopping Audit Service...")
    await stop_kafka_consumer()
    logger.info("Audit Service stopped")


# ==================== Main ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
