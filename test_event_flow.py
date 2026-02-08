import asyncio
import sys
sys.path.append('backend')

from datetime import datetime
from uuid import UUID
from sqlmodel import Session
from database import engine
from models import Task
from kafka_publisher import publish_task_created

async def test_create_task_with_event():
    user_id = "9b459f03-3be0-4c9a-ac1b-f4d454f68d55"
    
    print("=" * 60)
    print("🧪 TEST 1: Create Task + Publish Event")
    print("=" * 60)
    
    # Create task in database
    with Session(engine) as session:
        task = Task(
            user_id=UUID(user_id),
            title="Test Event-Driven Task",
            description="Testing Part B event publishing and microservices",
            is_complete=False,
            priority="high",
            tags=["test", "part-b", "events"],
            due_date=datetime.fromisoformat("2026-02-10T15:00:00"),
            recurring_pattern=None,
            recurring_enabled=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task)
        session.commit()
        session.refresh(task)
        
        print(f"\n✅ Task Created in Database:")
        print(f"   ID: {task.id}")
        print(f"   Title: {task.title}")
        print(f"   Priority: {task.priority}")
        print(f"   Tags: {task.tags}")
        print(f"   Due Date: {task.due_date}")
        
        task_id = task.id
        task_data = {
            "task_id": task.id,
            "title": task.title,
            "description": task.description,
            "priority": task.priority,
            "tags": task.tags,
            "due_date": task.due_date.isoformat() if task.due_date else None,
        }
    
    # Publish event to Kafka
    print(f"\n📤 Publishing task.created event to Kafka...")
    success = await publish_task_created(
        task_id=task_id,
        user_id=user_id,
        task_data=task_data
    )
    
    if success:
        print(f"✅ Event published successfully!")
    else:
        print(f"❌ Event publishing failed")
    
    print(f"\n⏳ Waiting 5 seconds for microservices to process event...")
    await asyncio.sleep(5)
    
    # Check audit log
    from models import AuditLog
    with Session(engine) as session:
        from sqlmodel import select
        audit_entries = session.exec(
            select(AuditLog).where(AuditLog.task_id == task_id)
        ).all()
        
        print(f"\n📋 Audit Log Entries: {len(audit_entries)}")
        for entry in audit_entries:
            print(f"   - Event: {entry.event_type}")
            print(f"     Event ID: {entry.event_id}")
            print(f"     Timestamp: {entry.timestamp}")
    
    print("\n" + "=" * 60)
    return task_id

if __name__ == "__main__":
    task_id = asyncio.run(test_create_task_with_event())
    print(f"\n✅ Test completed! Task ID: {task_id}")
