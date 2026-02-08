"""
Pydantic schemas for request/response models (Phase III - AI Chatbot).
Used for API endpoint validation and documentation.
"""

from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    """
    Request model for chat endpoint.

    Attributes:
        conversation_id: Optional conversation ID (omit to create new conversation)
        message: User's message text (required)
    """

    conversation_id: Optional[int] = Field(
        default=None,
        description="Existing conversation ID (omit to start new conversation)",
        examples=[1, 42, None],
    )
    message: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="User's message to the AI assistant",
        examples=[
            "Add a task to buy groceries",
            "Show me my tasks",
            "Mark task 3 as done",
        ],
    )


class ChatResponse(BaseModel):
    """
    Response model for chat endpoint.

    Attributes:
        conversation_id: ID of the conversation (new or existing)
        response: AI assistant's response message
        tool_calls: List of MCP tools invoked by the agent
    """

    conversation_id: int = Field(
        ...,
        description="Conversation ID for subsequent messages",
        examples=[1, 42],
    )
    response: str = Field(
        ...,
        description="AI assistant's response to the user",
        examples=[
            "Done! I've added 'Buy groceries' to your todo list.",
            "Here are your tasks: 1. Buy milk (pending), 2. Call mom (completed)",
        ],
    )
    tool_calls: list[str] = Field(
        default_factory=list,
        description="List of MCP tools called by the agent",
        examples=[["add_task"], ["list_tasks"], ["complete_task", "list_tasks"]],
    )
