"""
Test script for MCP Server tools (Phase III).
Tests all 5 tools with security validation.
"""

import asyncio
import json
from uuid import uuid4
from sqlmodel import Session
from database import engine
from models import User
import bcrypt

# Import MCP tool functions
from mcp_server import add_task, list_tasks, complete_task, delete_task, update_task


def create_test_users(user_id_1: str, user_id_2: str):
    """Create test users in the database."""
    with Session(engine) as session:
        # Check if users already exist
        from sqlmodel import select
        from uuid import UUID

        existing_user_1 = session.exec(select(User).where(User.id == UUID(user_id_1))).first()
        existing_user_2 = session.exec(select(User).where(User.id == UUID(user_id_2))).first()

        if not existing_user_1:
            user1 = User(
                id=UUID(user_id_1),
                email=f"test1_{user_id_1[:8]}@example.com",
                name="Test User 1",
                password_hash=bcrypt.hashpw("test123".encode(), bcrypt.gensalt()).decode(),
            )
            session.add(user1)

        if not existing_user_2:
            user2 = User(
                id=UUID(user_id_2),
                email=f"test2_{user_id_2[:8]}@example.com",
                name="Test User 2",
                password_hash=bcrypt.hashpw("test123".encode(), bcrypt.gensalt()).decode(),
            )
            session.add(user2)

        session.commit()


def cleanup_test_users(user_id_1: str, user_id_2: str):
    """Delete test users and their data."""
    with Session(engine) as session:
        from sqlmodel import select
        from uuid import UUID

        user1 = session.exec(select(User).where(User.id == UUID(user_id_1))).first()
        user2 = session.exec(select(User).where(User.id == UUID(user_id_2))).first()

        if user1:
            session.delete(user1)
        if user2:
            session.delete(user2)

        session.commit()


async def test_mcp_tools():
    """Test all MCP tools with valid/invalid scenarios."""

    # Generate test user_id (UUID format)
    test_user_id = str(uuid4())
    other_user_id = str(uuid4())

    print("=" * 60)
    print("MCP TOOLS TEST SUITE")
    print("=" * 60)
    print(f"Test User ID: {test_user_id}")
    print(f"Other User ID: {other_user_id}\n")

    # Create test users in database
    print("Setting up test users...")
    create_test_users(test_user_id, other_user_id)
    print("[OK] Test users created\n")

    try:
        # ====================================================================
        # TEST 1: add_task - Valid task creation
        # ====================================================================
        print("TEST 1: add_task - Create valid task")
        print("-" * 60)
        result = await add_task(
            user_id=test_user_id,
            title="Buy groceries",
            description="Milk, eggs, bread"
        )
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        assert "task_id" in data, "Missing task_id"
        assert data["status"] == "created", "Wrong status"
        task_id_1 = data["task_id"]
        print(f"[OK] Created task_id: {task_id_1}\n")

        # ========================================================================
        # TEST 2: add_task - Title validation (empty title)
        # ========================================================================
        print("TEST 2: add_task - Empty title validation")
        print("-" * 60)
        result = await add_task(user_id=test_user_id, title="", description="")
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        assert "error" in data, "Should reject empty title"
        print("[OK] Correctly rejected empty title\n")

        # ========================================================================
        # TEST 3: add_task - Title length validation (>100 chars)
        # ========================================================================
        print("TEST 3: add_task - Title length validation")
        print("-" * 60)
        long_title = "A" * 101
        result = await add_task(user_id=test_user_id, title=long_title, description="")
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        assert "error" in data, "Should reject title >100 chars"
        print("[OK] Correctly rejected long title\n")

        # ========================================================================
        # TEST 4: add_task - Create second task
        # ========================================================================
        print("TEST 4: add_task - Create second task")
        print("-" * 60)
        result = await add_task(
        user_id=test_user_id,
        title="Call dentist",
        description=""
        )
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        task_id_2 = data["task_id"]
        print(f"[OK] Created task_id: {task_id_2}\n")

        # ========================================================================
        # TEST 5: list_tasks - List all tasks
        # ========================================================================
        print("TEST 5: list_tasks - List all tasks")
        print("-" * 60)
        result = await list_tasks(user_id=test_user_id, status="all")
        data = json.loads(result[0].text)
        print(f"[OK] Result: {json.dumps(data, indent=2)}")
        assert len(data) == 2, f"Expected 2 tasks, got {len(data)}"
        print(f"[OK] Found {len(data)} tasks\n")

        # ========================================================================
        # TEST 6: complete_task - Mark first task complete
        # ========================================================================
        print("TEST 6: complete_task - Mark task complete")
        print("-" * 60)
        result = await complete_task(user_id=test_user_id, task_id=task_id_1)
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        assert data["status"] == "completed", "Wrong status"
        print("[OK] Task marked as completed\n")

        # ========================================================================
        # TEST 7: list_tasks - Filter completed tasks
        # ========================================================================
        print("TEST 7: list_tasks - Filter completed tasks")
        print("-" * 60)
        result = await list_tasks(user_id=test_user_id, status="completed")
        data = json.loads(result[0].text)
        print(f"[OK] Result: {json.dumps(data, indent=2)}")
        assert len(data) == 1, f"Expected 1 completed task, got {len(data)}"
        assert data[0]["completed"] == True, "Task should be completed"
        print(f"[OK] Found {len(data)} completed task\n")

        # ========================================================================
        # TEST 8: list_tasks - Filter pending tasks
        # ========================================================================
        print("TEST 8: list_tasks - Filter pending tasks")
        print("-" * 60)
        result = await list_tasks(user_id=test_user_id, status="pending")
        data = json.loads(result[0].text)
        print(f"[OK] Result: {json.dumps(data, indent=2)}")
        assert len(data) == 1, f"Expected 1 pending task, got {len(data)}"
        assert data[0]["completed"] == False, "Task should be pending"
        print(f"[OK] Found {len(data)} pending task\n")

        # ========================================================================
        # TEST 9: update_task - Update task title
        # ========================================================================
        print("TEST 9: update_task - Update task title")
        print("-" * 60)
        result = await update_task(
        user_id=test_user_id,
        task_id=task_id_2,
        title="Call dentist ASAP",
        description=None
        )
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        assert data["status"] == "updated", "Wrong status"
        assert data["title"] == "Call dentist ASAP", "Title not updated"
        print("[OK] Task title updated successfully\n")

        # ========================================================================
        # TEST 10: update_task - Update description only
        # ========================================================================
        print("TEST 10: update_task - Update description only")
        print("-" * 60)
        result = await update_task(
        user_id=test_user_id,
        task_id=task_id_2,
        title=None,
        description="Schedule for next week"
        )
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        assert data["status"] == "updated", "Wrong status"
        print("[OK] Task description updated successfully\n")

        # ========================================================================
        # TEST 11: SECURITY - Try to access other user's task
        # ========================================================================
        print("TEST 11: SECURITY - Access other user's task")
        print("-" * 60)
        result = await complete_task(user_id=other_user_id, task_id=task_id_1)
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        assert "error" in data, "Should deny access to other user's task"
        assert "not found or access denied" in data["error"].lower(), "Wrong error message"
        print("[OK] Correctly denied access (SECURITY PASS)\n")

        # ========================================================================
        # TEST 12: SECURITY - Try to list other user's tasks
        # ========================================================================
        print("TEST 12: SECURITY - List other user's tasks")
        print("-" * 60)
        result = await list_tasks(user_id=other_user_id, status="all")
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        assert len(data) == 0, "Should return empty list for other user"
        print("[OK] Correctly returned empty list (SECURITY PASS)\n")

        # ========================================================================
        # TEST 13: delete_task - Delete second task
        # ========================================================================
        print("TEST 13: delete_task - Delete task")
        print("-" * 60)
        result = await delete_task(user_id=test_user_id, task_id=task_id_2)
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        assert data["status"] == "deleted", "Wrong status"
        print("[OK] Task deleted successfully\n")

        # ========================================================================
        # TEST 14: list_tasks - Verify deletion
        # ========================================================================
        print("TEST 14: list_tasks - Verify deletion")
        print("-" * 60)
        result = await list_tasks(user_id=test_user_id, status="all")
        data = json.loads(result[0].text)
        print(f"[OK] Result: {json.dumps(data, indent=2)}")
        assert len(data) == 1, f"Expected 1 task after deletion, got {len(data)}"
        print(f"[OK] Verified: {len(data)} task remaining\n")

        # ========================================================================
        # TEST 15: delete_task - Try to delete non-existent task
        # ========================================================================
        print("TEST 15: delete_task - Delete non-existent task")
        print("-" * 60)
        result = await delete_task(user_id=test_user_id, task_id=99999)
        data = json.loads(result[0].text)
        print(f"[OK] Result: {data}")
        assert "error" in data, "Should return error for non-existent task"
        print("[OK] Correctly handled non-existent task\n")

        # ========================================================================
        # SUMMARY
        # ========================================================================
        print("=" * 60)
        print("ALL TESTS PASSED!")
        print("=" * 60)
        print("[OK] add_task: Create, validate title, validate length")
        print("[OK] list_tasks: List all, filter completed, filter pending")
        print("[OK] complete_task: Mark complete, security check")
        print("[OK] update_task: Update title, update description")
        print("[OK] delete_task: Delete, verify deletion, non-existent")
        print("[OK] SECURITY: User isolation verified (2 tests)")
        print("\n[PASS] MCP Server ready for OpenAI Agent integration!")
        print("=" * 60)

    finally:
        # Cleanup test users
        print("\nCleaning up test users...")
        cleanup_test_users(test_user_id, other_user_id)
        print("[OK] Cleanup complete")


if __name__ == "__main__":
    asyncio.run(test_mcp_tools())
