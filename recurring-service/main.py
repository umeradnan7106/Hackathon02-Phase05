# T127-T148: Recurring Task Service
# Microservice that listens for task.completed events and auto-creates next occurrence

import os
import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from fastapi import FastAPI
from aiokafka import AIOKafkaConsumer
from aiokafka.errors import KafkaError
from sqlmodel import Session, create_engine, select, Field, SQLModel, Column
from sqlalchemy import func, ARRAY, String
from uuid import UUID
import httpx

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
app = FastAPI(title="Recurring Task Service", version="1.0.0")

# Kafka consumer
consumer: AIOKafkaConsumer = None


# ==================== Database Models ====================

class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    title: str
    description: Optional[str] = None
    is_complete: bool = False
    priority: str = "medium"
    tags: Optional[List[str]] = Field(default=None, sa_column=Column(ARRAY(String)))
    due_date: Optional[datetime] = None
    recurring_pattern: Optional[str] = None
    recurring_enabled: Optional[bool] = False
    parent_task_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime


# ==================== Kafka Event Consumer ====================

async def start_kafka_consumer():
    """Start Kafka consumer for task events."""
    global consumer

    try:
        consumer = AIOKafkaConsumer(
            'task-events',
            bootstrap_servers=KAFKA_BROKER,
            group_id='recurring-service',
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
            event_id = event.get('id')

            logger.info(f"Received event: {event_type} (id: {event_id})")

            # Process task.completed events
            if event_type == "task.completed":
                await process_task_completed_event(event)

    except Exception as e:
        logger.error(f"Error consuming events: {e}")


async def stop_kafka_consumer():
    """Stop Kafka consumer."""
    if consumer:
        await consumer.stop()
        logger.info("Kafka consumer stopped")


# ==================== Event Handlers ====================

async def process_task_completed_event(event: Dict[str, Any]):
    """
    Process task.completed event.

    If the completed task has recurring_enabled=True:
    1. Calculate next due date based on recurring_pattern
    2. Create a new task with same properties
    3. Link it to the completed task via parent_task_id

    Args:
        event: CloudEvents format event with task data
    """
    try:
        data = event.get('data', {})
        task_id = data.get('task_id')
        user_id = data.get('user_id')
        recurring_enabled = data.get('recurring_enabled', False)
        task_data = data.get('task', {})

        if not recurring_enabled:
            logger.info(f"Task {task_id} is not recurring, skipping")
            return

        recurring_pattern = task_data.get('recurring_pattern')
        if not recurring_pattern:
            logger.warning(f"Task {task_id} has recurring_enabled but no recurring_pattern")
            return

        # Calculate next due date
        current_due_date = task_data.get('due_date')
        if not current_due_date:
            logger.warning(f"Task {task_id} has no due_date, cannot calculate next occurrence")
            return

        next_due_date = calculate_next_due_date(current_due_date, recurring_pattern)
        if not next_due_date:
            logger.error(f"Failed to calculate next due date for task {task_id}")
            return

        # Create next occurrence
        new_task_id = await create_next_task(
            user_id=user_id,
            parent_task_id=task_id,
            task_data=task_data,
            next_due_date=next_due_date
        )

        if new_task_id:
            logger.info(f"Created recurring task {new_task_id} for completed task {task_id}")
        else:
            logger.error(f"Failed to create recurring task for {task_id}")

    except Exception as e:
        logger.error(f"Error processing task.completed event: {e}")


def calculate_next_due_date(current_due_date_str: str, pattern: str) -> Optional[str]:
    """
    Calculate next due date based on recurring pattern.

    Args:
        current_due_date_str: Current due date in ISO format
        pattern: Recurring pattern (daily, weekly, monthly)

    Returns:
        Next due date in ISO format, or None if calculation fails
    """
    try:
        current = datetime.fromisoformat(current_due_date_str.replace("Z", "+00:00"))

        if pattern == "daily":
            next_date = current + timedelta(days=1)
        elif pattern == "weekly":
            next_date = current + timedelta(weeks=1)
        elif pattern == "monthly":
            # Add approximately 30 days (simplified, doesn't handle month boundaries perfectly)
            next_date = current + timedelta(days=30)
        else:
            logger.error(f"Unknown recurring pattern: {pattern}")
            return None

        return next_date.isoformat()

    except Exception as e:
        logger.error(f"Error calculating next due date: {e}")
        return None


async def create_next_task(
    user_id: str,
    parent_task_id: int,
    task_data: Dict[str, Any],
    next_due_date: str
) -> Optional[int]:
    """
    Create the next occurrence of a recurring task.

    Args:
        user_id: User ID who owns the task
        parent_task_id: ID of the completed task
        task_data: Original task data
        next_due_date: Calculated next due date

    Returns:
        New task ID, or None if creation fails
    """
    try:
        with Session(engine) as session:
            new_task = Task(
                user_id=user_id,
                title=task_data.get('title', 'Recurring Task'),
                description=task_data.get('description'),
                is_complete=False,
                priority=task_data.get('priority', 'medium'),
                tags=task_data.get('tags', []),
                due_date=datetime.fromisoformat(next_due_date.replace("Z", "+00:00")),
                recurring_pattern=task_data.get('recurring_pattern'),
                recurring_enabled=True,
                parent_task_id=parent_task_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(new_task)
            session.commit()
            session.refresh(new_task)

            logger.info(f"Created task {new_task.id} as next occurrence of task {parent_task_id}")
            return new_task.id

    except Exception as e:
        logger.error(f"Error creating next task: {e}")
        return None


# ==================== FastAPI Endpoints ====================

@app.get("/health")
async def health_check():
    """Health check endpoint for Kubernetes/Docker."""
    return {
        "status": "healthy",
        "service": "recurring-service",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/metrics")
async def metrics():
    """Metrics endpoint for monitoring."""
    with Session(engine) as session:
        total_recurring = session.exec(
            select(func.count(Task.id)).where(Task.recurring_enabled == True)
        ).one()

        active_recurring = session.exec(
            select(func.count(Task.id)).where(
                Task.recurring_enabled == True,
                Task.is_complete == False
            )
        ).one()

    return {
        "total_recurring_tasks": total_recurring,
        "active_recurring_tasks": active_recurring,
        "timestamp": datetime.utcnow().isoformat()
    }


# ==================== Startup/Shutdown ====================

@app.on_event("startup")
async def startup_event():
    """Start Kafka consumer on startup."""
    logger.info("Starting Recurring Task Service...")
    await start_kafka_consumer()
    logger.info("Recurring Task Service started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Stop Kafka consumer on shutdown."""
    logger.info("Stopping Recurring Task Service...")
    await stop_kafka_consumer()
    logger.info("Recurring Task Service stopped")


# ==================== Main ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
