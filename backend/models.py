"""
Database models for User and Task entities.
Uses SQLModel for ORM with automatic table creation.
"""

from datetime import datetime
from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship, Column
from sqlalchemy import ARRAY, String
from sqlalchemy.dialects.postgresql import JSONB
from uuid import UUID, uuid4
from pydantic import field_validator


class User(SQLModel, table=True):
    """
    User account model - managed by Better Auth library.

    Attributes:
        id: Unique user identifier (UUID v4)
        email: User's email address (unique, required for login)
        name: User's display name (optional)
        password_hash: Bcrypt-hashed password (never expose in API responses)
        created_at: Account creation timestamp

    Relationships:
        tasks: All tasks owned by this user (one-to-many)
    """

    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True, nullable=False, max_length=255)
    name: Optional[str] = Field(default=None, max_length=100)
    password_hash: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    tasks: list["Task"] = Relationship(back_populates="user", cascade_delete=True)
    conversations: list["Conversation"] = Relationship(back_populates="user", cascade_delete=True)
    messages: list["Message"] = Relationship(back_populates="user", cascade_delete=True)


class Task(SQLModel, table=True):
    """
    Task model for todo items with advanced features (Phase V).

    Attributes:
        id: Auto-incrementing task identifier
        user_id: Foreign key to users table (CASCADE delete)
        title: Task title (1-100 characters, required)
        description: Task details (max 500 characters, optional)
        is_complete: Completion status (default: False)
        created_at: Task creation timestamp
        updated_at: Last modification timestamp

        # Phase V - Advanced Features (Part A)
        priority: Task priority (high/medium/low, default: medium)
        tags: Array of task tags for categorization (e.g., ["work", "urgent"])
        due_date: Task deadline timestamp (optional)
        recurring_pattern: Recurring frequency (daily/weekly/monthly)
        recurring_enabled: Whether task auto-recreates when completed
        parent_task_id: Reference to parent task (for subtasks or recurring chains)

    Relationships:
        user: The user who owns this task (many-to-one)
        reminders: Scheduled reminders for this task (one-to-many)

    Indexes:
        idx_tasks_user_id: For fast filtering by user_id
        idx_tasks_is_complete: For filtering complete/incomplete tasks
        idx_tasks_priority: For priority-based sorting
        idx_tasks_tags: GIN index for tag array queries
        idx_tasks_due_date: For due date filtering
    """

    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False, index=True)
    title: str = Field(nullable=False, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    is_complete: bool = Field(default=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Phase V - Advanced Features (T019-T024)
    priority: Optional[str] = Field(default="medium", max_length=10)
    tags: Optional[List[str]] = Field(default=None, sa_column=Column(ARRAY(String)))
    due_date: Optional[datetime] = Field(default=None)
    recurring_pattern: Optional[str] = Field(default=None, max_length=20)
    recurring_enabled: Optional[bool] = Field(default=False)
    parent_task_id: Optional[int] = Field(default=None, foreign_key="tasks.id")

    # Relationship to user
    user: User = Relationship(back_populates="tasks")

    # Phase V - Relationships (T027)
    reminders: List["Reminder"] = Relationship(back_populates="task", cascade_delete=True)

    # Validation for priority field (T028)
    @field_validator("priority")
    @classmethod
    def validate_priority(cls, v: Optional[str]) -> Optional[str]:
        """Validate priority is one of: high, medium, low"""
        if v is None:
            return "medium"
        if v not in ["high", "medium", "low"]:
            raise ValueError("Priority must be one of: high, medium, low")
        return v

    # Validation for recurring_pattern field
    @field_validator("recurring_pattern")
    @classmethod
    def validate_recurring_pattern(cls, v: Optional[str]) -> Optional[str]:
        """Validate recurring_pattern is one of: daily, weekly, monthly"""
        if v is None:
            return None
        if v not in ["daily", "weekly", "monthly"]:
            raise ValueError("Recurring pattern must be one of: daily, weekly, monthly")
        return v


class Conversation(SQLModel, table=True):
    """
    Conversation model for chat sessions (Phase III - AI Chatbot).

    Attributes:
        id: Auto-incrementing conversation identifier
        user_id: Foreign key to users table (CASCADE delete)
        created_at: Conversation creation timestamp
        updated_at: Last message timestamp

    Relationships:
        user: The user who owns this conversation (many-to-one)
        messages: All messages in this conversation (one-to-many)

    Indexes:
        idx_conversations_user_id: For fast filtering by user_id
    """

    __tablename__ = "conversations"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="conversations")
    messages: list["Message"] = Relationship(back_populates="conversation", cascade_delete=True)


class Message(SQLModel, table=True):
    """
    Message model for conversation history (Phase III - AI Chatbot).

    Attributes:
        id: Auto-incrementing message identifier
        user_id: Foreign key to users table (for data isolation)
        conversation_id: Foreign key to conversations table (CASCADE delete)
        role: Message sender ("user" or "assistant")
        content: Message text content
        created_at: Message creation timestamp

    Relationships:
        user: The user who owns this message (many-to-one)
        conversation: The conversation this message belongs to (many-to-one)

    Indexes:
        idx_messages_user_id: For data isolation checks
        idx_messages_conversation_id: For loading conversation history
        idx_messages_created_at: For chronological ordering
    """

    __tablename__ = "messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False, index=True)
    conversation_id: int = Field(foreign_key="conversations.id", nullable=False, index=True)
    role: str = Field(nullable=False)  # "user" or "assistant"
    content: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

    # Relationships
    user: User = Relationship(back_populates="messages")
    conversation: Conversation = Relationship(back_populates="messages")


class Reminder(SQLModel, table=True):
    """
    Reminder model for scheduled task notifications (Phase V - US3).

    Attributes:
        id: Auto-incrementing reminder identifier
        task_id: Foreign key to tasks table (CASCADE delete)
        user_id: Foreign key to users table (CASCADE delete)
        remind_at: When to send the reminder (timestamp)
        sent: Whether the reminder has been delivered
        sent_at: When the reminder was delivered (timestamp)
        notification_method: Notification channel (console, email, push)
        created_at: Reminder creation timestamp

    Relationships:
        task: The task this reminder is for (many-to-one)
        user: The user who will receive the reminder (many-to-one)

    Indexes:
        idx_reminders_task_id: For querying reminders by task
        idx_reminders_user_id: For querying reminders by user
        idx_reminders_remind_at: For finding due reminders
        idx_reminders_sent: For filtering pending reminders
    """

    __tablename__ = "reminders"

    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="tasks.id", nullable=False, index=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False, index=True)
    remind_at: datetime = Field(nullable=False, index=True)
    sent: bool = Field(default=False, index=True)
    sent_at: Optional[datetime] = Field(default=None)
    notification_method: str = Field(default="console", max_length=20)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships (T027)
    task: Task = Relationship(back_populates="reminders")
    user: User = Relationship()


class AuditLog(SQLModel, table=True):
    """
    Audit log model for complete event history (Phase V - US4).

    Attributes:
        id: Auto-incrementing audit log identifier
        event_id: Unique event identifier (UUID) for idempotency
        event_type: Event name (task.created, task.updated, task.completed, etc.)
        user_id: Foreign key to users table
        task_id: Foreign key to tasks table (optional, SET NULL on delete)
        event_data: Full event payload as JSONB (task data, changes, metadata)
        timestamp: Event occurrence timestamp

    Indexes:
        idx_audit_log_event_id: For idempotency checks
        idx_audit_log_user_id: For user event history
        idx_audit_log_task_id: For task event history
        idx_audit_log_event_type: For filtering by event type
        idx_audit_log_timestamp: For chronological ordering
    """

    __tablename__ = "audit_log"

    id: Optional[int] = Field(default=None, primary_key=True)
    event_id: UUID = Field(nullable=False, unique=True, index=True)
    event_type: str = Field(nullable=False, max_length=50, index=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False, index=True)
    task_id: Optional[int] = Field(default=None, foreign_key="tasks.id", index=True)
    event_data: Optional[dict] = Field(default=None, sa_column=Column("event_data", JSONB))
    timestamp: datetime = Field(default_factory=datetime.utcnow, index=True)

    # Relationships
    user: User = Relationship()
    task: Optional[Task] = Relationship()
