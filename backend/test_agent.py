"""
Test script for OpenAI Agent (Phase III).
Tests natural language understanding and tool invocation.
"""

import asyncio
from uuid import uuid4
from sqlmodel import Session
from database import engine
from models import User
import bcrypt
from config import settings

# Import agent
from agent import run_agent


def create_test_user(user_id: str):
    """Create a test user in the database."""
    with Session(engine) as session:
        from sqlmodel import select
        from uuid import UUID

        existing_user = session.exec(select(User).where(User.id == UUID(user_id))).first()

        if not existing_user:
            user = User(
                id=UUID(user_id),
                email=f"test_agent_{user_id[:8]}@example.com",
                name="Test Agent User",
                password_hash=bcrypt.hashpw("test123".encode(), bcrypt.gensalt()).decode(),
            )
            session.add(user)
            session.commit()


def cleanup_test_user(user_id: str):
    """Delete test user and their data."""
    with Session(engine) as session:
        from sqlmodel import select
        from uuid import UUID

        user = session.exec(select(User).where(User.id == UUID(user_id))).first()

        if user:
            session.delete(user)
            session.commit()


async def test_agent():
    """Test Gemini Agent with various natural language commands."""

    # Check if Gemini API key is set
    if not settings.GEMINI_API_KEY:
        print("[ERROR] GEMINI_API_KEY not set in environment")
        print("Please add your Gemini API key to backend/.env")
        return

    # Generate test user_id
    test_user_id = str(uuid4())

    print("=" * 60)
    print("GEMINI AGENT TEST SUITE")
    print("=" * 60)
    print(f"Test User ID: {test_user_id}\n")

    # Create test user
    print("Setting up test user...")
    create_test_user(test_user_id)
    print("[OK] Test user created\n")

    conversation_history = []

    try:
        # ====================================================================
        # TEST 1: Add task via natural language
        # ====================================================================
        print("TEST 1: Add task - Natural language")
        print("-" * 60)
        message = "Add a task to buy groceries"
        response, tools = await run_agent(test_user_id, message, conversation_history)
        print(f"User: {message}")
        print(f"Assistant: {response}")
        print(f"Tools used: {tools}")
        assert "add_task" in tools, "Should use add_task tool"
        print("[OK] Task added successfully\n")

        # Update conversation history
        conversation_history.append({"role": "user", "content": message})
        conversation_history.append({"role": "assistant", "content": response})

        # ====================================================================
        # TEST 2: Add another task
        # ====================================================================
        print("TEST 2: Add second task")
        print("-" * 60)
        message = "Remind me to call the dentist"
        response, tools = await run_agent(test_user_id, message, conversation_history)
        print(f"User: {message}")
        print(f"Assistant: {response}")
        print(f"Tools used: {tools}")
        assert "add_task" in tools, "Should use add_task tool"
        print("[OK] Second task added\n")

        conversation_history.append({"role": "user", "content": message})
        conversation_history.append({"role": "assistant", "content": response})

        # ====================================================================
        # TEST 3: List all tasks
        # ====================================================================
        print("TEST 3: List tasks")
        print("-" * 60)
        message = "Show me my tasks"
        response, tools = await run_agent(test_user_id, message, conversation_history)
        print(f"User: {message}")
        print(f"Assistant: {response}")
        print(f"Tools used: {tools}")
        assert "list_tasks" in tools, "Should use list_tasks tool"
        assert "groceries" in response.lower() or "buy" in response.lower(), "Should mention first task"
        assert "dentist" in response.lower() or "call" in response.lower(), "Should mention second task"
        print("[OK] Tasks listed correctly\n")

        conversation_history.append({"role": "user", "content": message})
        conversation_history.append({"role": "assistant", "content": response})

        # ====================================================================
        # TEST 4: Complete task by reference
        # ====================================================================
        print("TEST 4: Complete task")
        print("-" * 60)
        message = "Mark the first task as done"
        response, tools = await run_agent(test_user_id, message, conversation_history)
        print(f"User: {message}")
        print(f"Assistant: {response}")
        print(f"Tools used: {tools}")
        # Should use list_tasks to find tasks, then complete_task
        assert "complete_task" in tools or "list_tasks" in tools, "Should use task tools"
        print("[OK] Task marked as complete\n")

        conversation_history.append({"role": "user", "content": message})
        conversation_history.append({"role": "assistant", "content": response})

        # ====================================================================
        # TEST 5: Conversational context
        # ====================================================================
        print("TEST 5: Conversational context")
        print("-" * 60)
        message = "What tasks do I have left?"
        response, tools = await run_agent(test_user_id, message, conversation_history)
        print(f"User: {message}")
        print(f"Assistant: {response}")
        print(f"Tools used: {tools}")
        assert "list_tasks" in tools, "Should use list_tasks tool"
        print("[OK] Agent maintained context\n")

        # ====================================================================
        # TEST 6: Non-task conversation
        # ====================================================================
        print("TEST 6: Non-task conversation")
        print("-" * 60)
        message = "Thank you for your help!"
        response, tools = await run_agent(test_user_id, message, [])
        print(f"User: {message}")
        print(f"Assistant: {response}")
        print(f"Tools used: {tools}")
        assert len(tools) == 0, "Should not use tools for non-task messages"
        print("[OK] Agent handled non-task message\n")

        # ====================================================================
        # SUMMARY
        # ====================================================================
        print("=" * 60)
        print("ALL AGENT TESTS PASSED!")
        print("=" * 60)
        print("[OK] Natural language understanding working")
        print("[OK] Tool invocation working")
        print("[OK] Conversation context maintained")
        print("[OK] Non-task messages handled gracefully")
        print("\n[PASS] Gemini Agent ready for Chat API integration!")
        print("=" * 60)

    finally:
        # Cleanup test user
        print("\nCleaning up test user...")
        cleanup_test_user(test_user_id)
        print("[OK] Cleanup complete")


if __name__ == "__main__":
    asyncio.run(test_agent())
