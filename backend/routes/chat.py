"""
Chat API endpoint for AI-powered todo assistant (Phase III).
Handles natural language conversations and maintains context.
"""

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from uuid import UUID

from database import get_session
from models import Conversation, Message, User
from schemas import ChatRequest, ChatResponse
from auth import get_current_user
from agent import run_agent


# Create router
router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """
    Chat with the AI assistant about tasks.

    Flow:
    1. Verify user authentication (JWT token)
    2. Load or create conversation
    3. Load conversation history from database
    4. Call OpenAI Agent with user message + history
    5. Save user message and assistant response
    6. Return response with conversation_id

    Args:
        request: ChatRequest with message and optional conversation_id
        session: Database session (auto-injected)
        current_user: Authenticated user (auto-injected)

    Returns:
        ChatResponse with conversation_id, response, and tool_calls

    Raises:
        HTTPException 404: Conversation not found or access denied
        HTTPException 500: Internal error (OpenAI API, database)

    Example:
        POST /chat
        {
            "conversation_id": null,
            "message": "Add a task to buy groceries"
        }

        Response:
        {
            "conversation_id": 1,
            "response": "Added task: Buy groceries",
            "tool_calls": ["add_task"]
        }
    """

    try:
        # ====================================================================
        # STEP 1: Load or create conversation
        # ====================================================================
        conversation = None

        if request.conversation_id:
            # Load existing conversation (with security check)
            statement = select(Conversation).where(
                Conversation.id == request.conversation_id,
                Conversation.user_id == current_user.id,
            )
            conversation = session.exec(statement).first()

            if not conversation:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found or access denied",
                )
        else:
            # Create new conversation
            conversation = Conversation(
                user_id=current_user.id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(conversation)
            session.commit()
            session.refresh(conversation)

        # ====================================================================
        # STEP 2: Load conversation history
        # ====================================================================
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation.id)
            .order_by(Message.created_at)
        )
        messages = session.exec(statement).all()

        # Format history for agent (exclude system messages)
        conversation_history = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
            if msg.role in ["user", "assistant"]
        ]

        # ====================================================================
        # STEP 3: Call Gemini Agent
        # ====================================================================
        assistant_response, tool_calls = await run_agent(
            user_id=str(current_user.id),
            message=request.message,
            conversation_history=conversation_history,
        )

        # ====================================================================
        # STEP 4: Save messages to database
        # ====================================================================
        # Save user message
        user_message = Message(
            user_id=current_user.id,
            conversation_id=conversation.id,
            role="user",
            content=request.message,
            created_at=datetime.utcnow(),
        )
        session.add(user_message)

        # Save assistant response
        assistant_message = Message(
            user_id=current_user.id,
            conversation_id=conversation.id,
            role="assistant",
            content=assistant_response,
            created_at=datetime.utcnow(),
        )
        session.add(assistant_message)

        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        session.add(conversation)

        session.commit()

        # ====================================================================
        # STEP 5: Return response
        # ====================================================================
        return ChatResponse(
            conversation_id=conversation.id,
            response=assistant_response,
            tool_calls=tool_calls,
        )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Log error and return 500
        print(f"Chat error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}",
        )
