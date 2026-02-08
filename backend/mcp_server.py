"""
MCP (Model Context Protocol) Server for Todo Task Operations (Phase V).
Exposes task management tools for the AI Agent to invoke.

Tools (Phase V - Part A):
    - add_task: Create a new task with priority, tags, due_date, recurring
    - list_tasks: List tasks with search, filtering (priority, tags), and sorting
    - complete_task: Mark a task as complete
    - delete_task: Permanently delete a task
    - update_task: Update task properties (title, description, priority, tags, due_date)
    - set_reminder: Schedule a reminder for a task
    - get_reminders: List pending reminders

All tools enforce user_id-based data isolation for multi-user security.
"""

import json
from datetime import datetime, timedelta
from typing import Optional, List
from uuid import UUID

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from sqlmodel import Session, select, or_, and_
from sqlalchemy import func

from database import engine
from models import Task, Reminder
# T103: Import Kafka event publishing functions
from kafka_publisher import (
    publish_task_created,
    publish_task_completed,
    publish_task_updated,
    publish_task_deleted,
)


# Initialize MCP Server
mcp_server = Server("todo-mcp")


@mcp_server.list_tools()
async def list_tools() -> list[Tool]:
    """
    List all available MCP tools for the OpenAI Agent.
    Called by the agent to discover available operations.
    """
    return [
        Tool(
            name="add_task",
            description="Create a new task for the user with priority, tags, due date, and recurring options",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID) from JWT token",
                    },
                    "title": {
                        "type": "string",
                        "description": "Task title (1-100 characters)",
                        "minLength": 1,
                        "maxLength": 100,
                    },
                    "description": {
                        "type": "string",
                        "description": "Task description (optional, max 500 characters)",
                        "maxLength": 500,
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["high", "medium", "low"],
                        "description": "Task priority level (default: medium)",
                        "default": "medium",
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Array of task tags (e.g., ['work', 'urgent'])",
                    },
                    "due_date": {
                        "type": "string",
                        "description": "Task due date in ISO format (e.g., '2024-12-31T23:59:59')",
                    },
                    "recurring_pattern": {
                        "type": "string",
                        "enum": ["daily", "weekly", "monthly"],
                        "description": "Recurring frequency (daily, weekly, or monthly)",
                    },
                    "recurring_enabled": {
                        "type": "boolean",
                        "description": "Enable automatic task recreation when completed",
                        "default": False,
                    },
                },
                "required": ["user_id", "title"],
            },
        ),
        Tool(
            name="list_tasks",
            description="List tasks with search, filtering (priority, tags, status), and sorting options",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID) from JWT token",
                    },
                    "status": {
                        "type": "string",
                        "enum": ["all", "pending", "completed"],
                        "description": "Filter by task status (default: all)",
                        "default": "all",
                    },
                    "search": {
                        "type": "string",
                        "description": "Search text to match in title or description",
                    },
                    "filter_priority": {
                        "type": "string",
                        "enum": ["high", "medium", "low"],
                        "description": "Filter by specific priority level",
                    },
                    "filter_tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Filter by tags (ANY match - task must have at least one of these tags)",
                    },
                    "sort_by": {
                        "type": "string",
                        "enum": ["created_at", "due_date", "priority", "title"],
                        "description": "Field to sort by (default: created_at)",
                        "default": "created_at",
                    },
                    "sort_order": {
                        "type": "string",
                        "enum": ["asc", "desc"],
                        "description": "Sort order: ascending or descending (default: asc)",
                        "default": "asc",
                    },
                },
                "required": ["user_id"],
            },
        ),
        Tool(
            name="complete_task",
            description="Mark a task as complete",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID) from JWT token",
                    },
                    "task_id": {
                        "type": "integer",
                        "description": "Task ID to mark as complete",
                    },
                },
                "required": ["user_id", "task_id"],
            },
        ),
        Tool(
            name="delete_task",
            description="Permanently delete a task",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID) from JWT token",
                    },
                    "task_id": {
                        "type": "integer",
                        "description": "Task ID to delete",
                    },
                },
                "required": ["user_id", "task_id"],
            },
        ),
        Tool(
            name="update_task",
            description="Update task properties (title, description, priority, tags, due_date)",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID) from JWT token",
                    },
                    "task_id": {
                        "type": "integer",
                        "description": "Task ID to update",
                    },
                    "title": {
                        "type": "string",
                        "description": "New task title (optional)",
                        "minLength": 1,
                        "maxLength": 100,
                    },
                    "description": {
                        "type": "string",
                        "description": "New task description (optional)",
                        "maxLength": 500,
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["high", "medium", "low"],
                        "description": "New priority level (optional)",
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "New tags array (optional, replaces existing tags)",
                    },
                    "due_date": {
                        "type": "string",
                        "description": "New due date in ISO format (optional)",
                    },
                },
                "required": ["user_id", "task_id"],
            },
        ),
        Tool(
            name="set_reminder",
            description="Schedule a reminder for a task before its due date",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID) from JWT token",
                    },
                    "task_id": {
                        "type": "integer",
                        "description": "Task ID to set reminder for",
                    },
                    "hours_before": {
                        "type": "integer",
                        "description": "Hours before due date to send reminder (e.g., 24 for 1 day)",
                    },
                },
                "required": ["user_id", "task_id", "hours_before"],
            },
        ),
        Tool(
            name="get_reminders",
            description="List pending reminders for the user",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID) from JWT token",
                    },
                },
                "required": ["user_id"],
            },
        ),
    ]


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """
    Execute an MCP tool based on name and arguments.
    Called by the AI Agent when it decides to invoke a tool.
    """
    if name == "add_task":
        return await add_task(
            user_id=arguments["user_id"],
            title=arguments["title"],
            description=arguments.get("description", ""),
            priority=arguments.get("priority", "medium"),
            tags=arguments.get("tags"),
            due_date=arguments.get("due_date"),
            recurring_pattern=arguments.get("recurring_pattern"),
            recurring_enabled=arguments.get("recurring_enabled", False),
        )
    elif name == "list_tasks":
        return await list_tasks(
            user_id=arguments["user_id"],
            status=arguments.get("status", "all"),
            search=arguments.get("search"),
            filter_priority=arguments.get("filter_priority"),
            filter_tags=arguments.get("filter_tags"),
            sort_by=arguments.get("sort_by", "created_at"),
            sort_order=arguments.get("sort_order", "asc"),
        )
    elif name == "complete_task":
        return await complete_task(
            user_id=arguments["user_id"],
            task_id=arguments["task_id"],
        )
    elif name == "delete_task":
        return await delete_task(
            user_id=arguments["user_id"],
            task_id=arguments["task_id"],
        )
    elif name == "update_task":
        return await update_task(
            user_id=arguments["user_id"],
            task_id=arguments["task_id"],
            title=arguments.get("title"),
            description=arguments.get("description"),
            priority=arguments.get("priority"),
            tags=arguments.get("tags"),
            due_date=arguments.get("due_date"),
        )
    elif name == "set_reminder":
        return await set_reminder(
            user_id=arguments["user_id"],
            task_id=arguments["task_id"],
            hours_before=arguments["hours_before"],
        )
    elif name == "get_reminders":
        return await get_reminders(
            user_id=arguments["user_id"],
        )
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


# ============================================================================
# MCP TOOL IMPLEMENTATIONS
# ============================================================================


async def add_task(
    user_id: str,
    title: str,
    description: str = "",
    priority: str = "medium",
    tags: Optional[List[str]] = None,
    due_date: Optional[str] = None,
    recurring_pattern: Optional[str] = None,
    recurring_enabled: bool = False,
) -> list[TextContent]:
    """
    Create a new task for the user with advanced features (Phase V).

    Args:
        user_id: User UUID (from JWT token)
        title: Task title (1-100 characters, required)
        description: Task description (max 500 characters, optional)
        priority: Task priority (high/medium/low, default: medium)
        tags: Array of task tags (e.g., ["work", "urgent"])
        due_date: Task due date in ISO format (e.g., "2024-12-31T23:59:59")
        recurring_pattern: Recurring frequency (daily/weekly/monthly)
        recurring_enabled: Enable automatic task recreation when completed

    Returns:
        TextContent with JSON result: {task_id, status, title, priority, tags, due_date, recurring}

    Security:
        - User can only create tasks for themselves
        - user_id is stored with the task for data isolation
    """
    try:
        # Validate inputs (T032)
        if not title or len(title.strip()) == 0:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "Title is required and cannot be empty"}),
                )
            ]

        if len(title) > 100:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "Title exceeds 100 characters"}),
                )
            ]

        if len(description) > 500:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "Description exceeds 500 characters"}),
                )
            ]

        # Validate priority (T032)
        if priority not in ["high", "medium", "low"]:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "Priority must be one of: high, medium, low"}),
                )
            ]

        # Parse due_date if provided (T031)
        due_date_obj = None
        if due_date:
            try:
                due_date_obj = datetime.fromisoformat(due_date.replace("Z", "+00:00"))
            except ValueError:
                return [
                    TextContent(
                        type="text",
                        text=json.dumps({"error": "Invalid due_date format. Use ISO format (e.g., '2024-12-31T23:59:59')"}),
                    )
                ]

        # Validate recurring_pattern (T065)
        if recurring_pattern and recurring_pattern not in ["daily", "weekly", "monthly"]:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "Recurring pattern must be one of: daily, weekly, monthly"}),
                )
            ]

        # Create task with all new fields (T033)
        with Session(engine) as session:
            task = Task(
                user_id=UUID(user_id),
                title=title.strip(),
                description=description.strip() if description else None,
                is_complete=False,
                priority=priority,
                tags=tags if tags else [],
                due_date=due_date_obj,
                recurring_pattern=recurring_pattern,
                recurring_enabled=recurring_enabled,
            )
            session.add(task)
            session.commit()
            session.refresh(task)

            result = {
                "task_id": task.id,
                "status": "created",
                "title": task.title,
                "priority": task.priority,
                "tags": task.tags or [],
                "due_date": task.due_date.isoformat() if task.due_date else None,
                "recurring_pattern": task.recurring_pattern,
                "recurring_enabled": task.recurring_enabled,
            }

            # T104: Publish task.created event to Kafka
            try:
                await publish_task_created(
                    task_id=task.id,
                    user_id=user_id,
                    task_data=result
                )
            except Exception as e:
                # Don't fail the request if event publishing fails
                print(f"Warning: Failed to publish task.created event: {e}")

            return [TextContent(type="text", text=json.dumps(result))]

    except ValueError as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Invalid input: {str(e)}"}),
            )
        ]
    except Exception as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Failed to create task: {str(e)}"}),
            )
        ]


async def list_tasks(
    user_id: str,
    status: str = "all",
    search: Optional[str] = None,
    filter_priority: Optional[str] = None,
    filter_tags: Optional[List[str]] = None,
    sort_by: str = "created_at",
    sort_order: str = "asc",
) -> list[TextContent]:
    """
    List tasks for the user with search, filtering, and sorting (Phase V - US1).

    Args:
        user_id: User UUID (from JWT token)
        status: Filter by status ("all", "pending", "completed")
        search: Search text to match in title or description (T034, T039)
        filter_priority: Filter by specific priority level (T035, T040)
        filter_tags: Filter by tags (ANY match) (T036, T041)
        sort_by: Field to sort by (created_at/due_date/priority/title) (T037, T042)
        sort_order: Sort order (asc/desc) (T038)

    Returns:
        TextContent with JSON array of tasks with all fields (T043)

    Security:
        - Only returns tasks WHERE task.user_id = user_id
        - Prevents cross-user data access
    """
    try:
        # Validate parameters
        if status not in ["all", "pending", "completed"]:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "Status must be all, pending, or completed"}),
                )
            ]

        if sort_by not in ["created_at", "due_date", "priority", "title"]:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "sort_by must be one of: created_at, due_date, priority, title"}),
                )
            ]

        if sort_order not in ["asc", "desc"]:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "sort_order must be asc or desc"}),
                )
            ]

        with Session(engine) as session:
            # Build query with user_id filtering (SECURITY)
            query = select(Task).where(Task.user_id == UUID(user_id))

            # Apply status filter
            if status == "pending":
                query = query.where(Task.is_complete == False)
            elif status == "completed":
                query = query.where(Task.is_complete == True)

            # Apply search filter (T039 - ILIKE for case-insensitive search)
            if search:
                search_pattern = f"%{search}%"
                query = query.where(
                    or_(
                        Task.title.ilike(search_pattern),
                        Task.description.ilike(search_pattern),
                    )
                )

            # Apply priority filter (T040)
            if filter_priority:
                query = query.where(Task.priority == filter_priority)

            # Apply tags filter (T041 - PostgreSQL array overlap operator &&)
            if filter_tags:
                query = query.where(Task.tags.overlap(filter_tags))

            # Apply sorting (T042)
            if sort_by == "priority":
                # Custom priority sort: high=1, medium=2, low=3
                priority_case = func.case(
                    (Task.priority == "high", 1),
                    (Task.priority == "medium", 2),
                    (Task.priority == "low", 3),
                    else_=4
                )
                if sort_order == "asc":
                    query = query.order_by(priority_case)
                else:
                    query = query.order_by(priority_case.desc())
            elif sort_by == "due_date":
                if sort_order == "asc":
                    query = query.order_by(Task.due_date.asc().nullslast())
                else:
                    query = query.order_by(Task.due_date.desc().nullslast())
            elif sort_by == "title":
                if sort_order == "asc":
                    query = query.order_by(Task.title.asc())
                else:
                    query = query.order_by(Task.title.desc())
            else:  # created_at (default)
                if sort_order == "asc":
                    query = query.order_by(Task.created_at.asc())
                else:
                    query = query.order_by(Task.created_at.desc())

            # Execute query
            tasks = session.exec(query).all()

            # Format results with all new fields (T043)
            result = [
                {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description or "",
                    "completed": task.is_complete,
                    "priority": task.priority,
                    "tags": task.tags or [],
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "recurring_pattern": task.recurring_pattern,
                    "recurring_enabled": task.recurring_enabled,
                    "parent_task_id": task.parent_task_id,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat(),
                }
                for task in tasks
            ]

            return [TextContent(type="text", text=json.dumps(result))]

    except ValueError as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Invalid input: {str(e)}"}),
            )
        ]
    except Exception as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Failed to list tasks: {str(e)}"}),
            )
        ]


async def complete_task(user_id: str, task_id: int) -> list[TextContent]:
    """
    Mark a task as complete.

    Args:
        user_id: User UUID (from JWT token)
        task_id: Task ID to complete

    Returns:
        TextContent with JSON result: {task_id, status, title}

    Security:
        - Verifies task.user_id == user_id before updating
        - Returns 403 if user doesn't own the task
    """
    try:
        with Session(engine) as session:
            # Find task with user_id verification (SECURITY)
            statement = select(Task).where(
                Task.id == task_id, Task.user_id == UUID(user_id)
            )
            task = session.exec(statement).first()

            if not task:
                return [
                    TextContent(
                        type="text",
                        text=json.dumps({"error": "Task not found or access denied"}),
                    )
                ]

            # Update task (idempotent - already completed tasks return success)
            task.is_complete = True
            task.updated_at = datetime.utcnow()
            session.add(task)
            session.commit()

            result = {
                "task_id": task.id,
                "status": "completed",
                "title": task.title,
            }

            # T105: Publish task.completed event to Kafka for recurring task service
            # Recurring service will listen and auto-create next occurrence if recurring_enabled=True
            try:
                await publish_task_completed(
                    task_id=task.id,
                    user_id=user_id,
                    task_data={
                        "title": task.title,
                        "description": task.description,
                        "priority": task.priority,
                        "tags": task.tags,
                        "due_date": task.due_date.isoformat() if task.due_date else None,
                        "recurring_pattern": task.recurring_pattern,
                    },
                    recurring_enabled=task.recurring_enabled or False
                )
            except Exception as e:
                # Don't fail the request if event publishing fails
                print(f"Warning: Failed to publish task.completed event: {e}")

            return [TextContent(type="text", text=json.dumps(result))]

    except ValueError as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Invalid user_id format: {str(e)}"}),
            )
        ]
    except Exception as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Failed to complete task: {str(e)}"}),
            )
        ]


async def delete_task(user_id: str, task_id: int) -> list[TextContent]:
    """
    Permanently delete a task.

    Args:
        user_id: User UUID (from JWT token)
        task_id: Task ID to delete

    Returns:
        TextContent with JSON result: {task_id, status, title}

    Security:
        - Verifies task.user_id == user_id before deleting
        - Returns 403 if user doesn't own the task
    """
    try:
        with Session(engine) as session:
            # Find task with user_id verification (SECURITY)
            statement = select(Task).where(
                Task.id == task_id, Task.user_id == UUID(user_id)
            )
            task = session.exec(statement).first()

            if not task:
                return [
                    TextContent(
                        type="text",
                        text=json.dumps({"error": "Task not found or access denied"}),
                    )
                ]

            # Store task data before deletion
            title = task.title
            task_data = {
                "title": task.title,
                "description": task.description,
                "priority": task.priority,
                "tags": task.tags,
            }

            # Delete task
            session.delete(task)
            session.commit()

            result = {
                "task_id": task_id,
                "status": "deleted",
                "title": title,
            }

            # T106: Publish task.deleted event to Kafka
            try:
                await publish_task_deleted(
                    task_id=task_id,
                    user_id=user_id,
                    task_data=task_data
                )
            except Exception as e:
                # Don't fail the request if event publishing fails
                print(f"Warning: Failed to publish task.deleted event: {e}")

            return [TextContent(type="text", text=json.dumps(result))]

    except ValueError as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Invalid user_id format: {str(e)}"}),
            )
        ]
    except Exception as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Failed to delete task: {str(e)}"}),
            )
        ]


async def update_task(
    user_id: str,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    priority: Optional[str] = None,
    tags: Optional[List[str]] = None,
    due_date: Optional[str] = None,
) -> list[TextContent]:
    """
    Update task properties - partial update (Phase V - US1, T044-T047).

    Args:
        user_id: User UUID (from JWT token)
        task_id: Task ID to update
        title: New title (optional, 1-100 chars if provided)
        description: New description (optional, max 500 chars if provided)
        priority: New priority (optional, high/medium/low)
        tags: New tags array (optional, replaces existing tags)
        due_date: New due date in ISO format (optional)

    Returns:
        TextContent with JSON result including all updated fields (T047)

    Security:
        - Verifies task.user_id == user_id before updating
        - Returns 403 if user doesn't own the task
    """
    try:
        # Validate at least one field provided (T046)
        if all(v is None for v in [title, description, priority, tags, due_date]):
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "At least one field must be provided"}),
                )
            ]

        # Validate field lengths
        if title is not None:
            if len(title.strip()) == 0:
                return [
                    TextContent(
                        type="text",
                        text=json.dumps({"error": "Title cannot be empty"}),
                    )
                ]
            if len(title) > 100:
                return [
                    TextContent(
                        type="text",
                        text=json.dumps({"error": "Title exceeds 100 characters"}),
                    )
                ]

        if description is not None and len(description) > 500:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "Description exceeds 500 characters"}),
                )
            ]

        # Validate priority
        if priority is not None and priority not in ["high", "medium", "low"]:
            return [
                TextContent(
                    type="text",
                    text=json.dumps({"error": "Priority must be one of: high, medium, low"}),
                )
            ]

        # Parse due_date if provided
        due_date_obj = None
        if due_date:
            try:
                due_date_obj = datetime.fromisoformat(due_date.replace("Z", "+00:00"))
            except ValueError:
                return [
                    TextContent(
                        type="text",
                        text=json.dumps({"error": "Invalid due_date format. Use ISO format"}),
                    )
                ]

        with Session(engine) as session:
            # Find task with user_id verification (SECURITY)
            statement = select(Task).where(
                Task.id == task_id, Task.user_id == UUID(user_id)
            )
            task = session.exec(statement).first()

            if not task:
                return [
                    TextContent(
                        type="text",
                        text=json.dumps({"error": "Task not found or access denied"}),
                    )
                ]

            # Store old values for event publishing
            old_data = {
                "title": task.title,
                "description": task.description,
                "priority": task.priority,
                "tags": task.tags,
                "due_date": task.due_date.isoformat() if task.due_date else None,
            }

            # Track what changed
            changes = {}
            if title is not None and title.strip() != task.title:
                changes["title"] = {"old": task.title, "new": title.strip()}
            if description is not None and (description.strip() if description else None) != task.description:
                changes["description"] = {"old": task.description, "new": description.strip() if description else None}
            if priority is not None and priority != task.priority:
                changes["priority"] = {"old": task.priority, "new": priority}
            if tags is not None and tags != task.tags:
                changes["tags"] = {"old": task.tags, "new": tags}
            if due_date is not None and due_date_obj != task.due_date:
                changes["due_date"] = {"old": task.due_date.isoformat() if task.due_date else None, "new": due_date}

            # Update provided fields only (T046 - partial update)
            if title is not None:
                task.title = title.strip()
            if description is not None:
                task.description = description.strip() if description else None
            if priority is not None:
                task.priority = priority
            if tags is not None:
                task.tags = tags
            if due_date is not None:
                task.due_date = due_date_obj

            task.updated_at = datetime.utcnow()
            session.add(task)
            session.commit()
            session.refresh(task)

            # Return updated task with all fields (T047)
            result = {
                "task_id": task.id,
                "status": "updated",
                "title": task.title,
                "description": task.description or "",
                "priority": task.priority,
                "tags": task.tags or [],
                "due_date": task.due_date.isoformat() if task.due_date else None,
                "recurring_pattern": task.recurring_pattern,
                "recurring_enabled": task.recurring_enabled,
            }

            # T107: Publish task.updated event to Kafka
            if changes:  # Only publish if something actually changed
                try:
                    await publish_task_updated(
                        task_id=task.id,
                        user_id=user_id,
                        old_data=old_data,
                        new_data=result,
                        changes=changes
                    )
                except Exception as e:
                    # Don't fail the request if event publishing fails
                    print(f"Warning: Failed to publish task.updated event: {e}")

            return [TextContent(type="text", text=json.dumps(result))]

    except ValueError as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Invalid input: {str(e)}"}),
            )
        ]
    except Exception as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Failed to update task: {str(e)}"}),
            )
        ]


async def set_reminder(
    user_id: str,
    task_id: int,
    hours_before: int,
) -> list[TextContent]:
    """
    Schedule a reminder for a task before its due date (Phase V - US3, T075-T079).

    Args:
        user_id: User UUID (from JWT token)
        task_id: Task ID to set reminder for
        hours_before: Hours before due date to send reminder (e.g., 24 for 1 day)

    Returns:
        TextContent with JSON result: {reminder_id, task_id, remind_at}

    Security:
        - Verifies task.user_id == user_id before creating reminder
        - Returns 403 if user doesn't own the task
    """
    try:
        with Session(engine) as session:
            # Find task with user_id verification (SECURITY)
            statement = select(Task).where(
                Task.id == task_id, Task.user_id == UUID(user_id)
            )
            task = session.exec(statement).first()

            if not task:
                return [
                    TextContent(
                        type="text",
                        text=json.dumps({"error": "Task not found or access denied"}),
                    )
                ]

            # Verify task has a due_date
            if not task.due_date:
                return [
                    TextContent(
                        type="text",
                        text=json.dumps({"error": "Task must have a due_date to set a reminder"}),
                    )
                ]

            # Calculate remind_at timestamp (T077)
            remind_at = task.due_date - timedelta(hours=hours_before)

            # Check if remind_at is in the past
            if remind_at < datetime.utcnow():
                return [
                    TextContent(
                        type="text",
                        text=json.dumps({"error": "Reminder time is in the past. Due date is too soon or hours_before is too large."}),
                    )
                ]

            # Create reminder record (T078)
            reminder = Reminder(
                task_id=task_id,
                user_id=UUID(user_id),
                remind_at=remind_at,
                sent=False,
                notification_method="console",
            )
            session.add(reminder)
            session.commit()
            session.refresh(reminder)

            # Return confirmation with remind_at timestamp (T079)
            result = {
                "reminder_id": reminder.id,
                "task_id": task_id,
                "task_title": task.title,
                "due_date": task.due_date.isoformat(),
                "remind_at": remind_at.isoformat(),
                "hours_before": hours_before,
                "status": "scheduled",
            }

            return [TextContent(type="text", text=json.dumps(result))]

    except ValueError as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Invalid input: {str(e)}"}),
            )
        ]
    except Exception as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Failed to set reminder: {str(e)}"}),
            )
        ]


async def get_reminders(user_id: str) -> list[TextContent]:
    """
    List pending reminders for the user (Phase V - US3, T080).

    Args:
        user_id: User UUID (from JWT token)

    Returns:
        TextContent with JSON array of pending reminders

    Security:
        - Only returns reminders WHERE reminder.user_id = user_id
    """
    try:
        with Session(engine) as session:
            # Query pending reminders for user
            query = select(Reminder).where(
                and_(
                    Reminder.user_id == UUID(user_id),
                    Reminder.sent == False
                )
            ).order_by(Reminder.remind_at)

            reminders = session.exec(query).all()

            # Format results
            result = [
                {
                    "reminder_id": reminder.id,
                    "task_id": reminder.task_id,
                    "remind_at": reminder.remind_at.isoformat(),
                    "notification_method": reminder.notification_method,
                    "created_at": reminder.created_at.isoformat(),
                }
                for reminder in reminders
            ]

            return [TextContent(type="text", text=json.dumps(result))]

    except ValueError as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Invalid user_id format: {str(e)}"}),
            )
        ]
    except Exception as e:
        return [
            TextContent(
                type="text",
                text=json.dumps({"error": f"Failed to get reminders: {str(e)}"}),
            )
        ]


# ============================================================================
# MCP SERVER ENTRY POINT
# ============================================================================


async def main():
    """
    Main entry point for MCP server.
    Runs the server using stdio transport.
    """
    async with stdio_server() as (read_stream, write_stream):
        await mcp_server.run(
            read_stream,
            write_stream,
            mcp_server.create_initialization_options(),
        )


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
