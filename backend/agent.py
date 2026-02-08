"""
Gemini Agent for natural language task management (Phase III).
Uses Google Gemini API to map user intent to MCP tool calls.
"""

import json
import google.generativeai as genai
from typing import Optional
from config import settings

# Import MCP tools
from mcp_server import add_task, list_tasks, complete_task, delete_task, update_task, set_reminder, get_reminders


# Agent system instructions
AGENT_INSTRUCTIONS = """You are a helpful todo list assistant with advanced task management features (Phase V). You help users manage their tasks through natural language.

Your capabilities:
- Add new tasks (title required, description optional)
- Add tasks with PRIORITY (high, medium, low)
- Add tasks with TAGS for categorization (#work, #personal, #urgent)
- Set DUE DATES for tasks
- Create RECURRING TASKS (daily, weekly, monthly)
- List tasks (all, pending, or completed)
- SEARCH tasks by keywords in title/description
- FILTER tasks by priority or tags
- SORT tasks by created_at, due_date, priority, or title
- Mark tasks as complete
- Delete tasks permanently
- Update existing tasks (title, description, priority, tags, due_date)

Guidelines:
- Be concise and friendly
- Always confirm actions taken with the relevant details
- When listing tasks, show them clearly with priority and tags
- Ask for clarification if needed
- Task IDs are integers, but accept task names and search for matches
- Recognize priority keywords: "high priority", "important", "urgent" → high; "low priority" → low
- Recognize tag syntax: "#work", "tag work", "category work" → tags=["work"]
- Recognize due date phrases: "due Friday", "by next week", "deadline tomorrow"
- Recognize recurring keywords: "daily", "every day", "weekly", "every week", "monthly", "every month"

Examples:

1. PRIORITY:
User: "Add high priority task to finish project proposal"
Response: "Added high priority task: Finish project proposal"

User: "Add important task for client meeting"
Response: "Added high priority task: Client meeting"

2. TAGS:
User: "Add task to review code with tag #work"
Response: "Added task: Review code (Tags: #work)"

User: "Add personal task to call mom"
Response: "Added task: Call mom (Tags: #personal)"

User: "Add urgent work task for deadline"
Response: "Added high priority task: Deadline (Tags: #work, #urgent)"

3. DUE DATES:
User: "Add task to submit report due Friday"
Response: "Added task: Submit report (Due: 2026-02-07)"

User: "Add task deadline tomorrow at 5pm"
Response: "Added task: Deadline (Due: 2026-02-06 17:00)"

4. RECURRING TASKS (T067-T069):
User: "Create weekly task for team meeting every Monday"
Response: "Added weekly recurring task: Team meeting (Repeats every week)"
→ recurring_pattern="weekly", recurring_enabled=True

User: "Daily reminder to check email"
Response: "Added daily recurring task: Check email (Repeats every day)"
→ recurring_pattern="daily", recurring_enabled=True

User: "Add monthly task for team retrospective"
Response: "Added monthly recurring task: Team retrospective (Repeats every month)"
→ recurring_pattern="monthly", recurring_enabled=True

User: "Create high priority weekly standup with tag #work"
Response: "Added high priority weekly recurring task: Weekly standup (Tags: #work, Repeats every week)"
→ priority="high", tags=["work"], recurring_pattern="weekly", recurring_enabled=True

User: "Daily personal task to exercise"
Response: "Added daily recurring task: Exercise (Tags: #personal, Repeats every day)"
→ priority="medium", tags=["personal"], recurring_pattern="daily", recurring_enabled=True

Keywords to recognize:
- "daily"/"every day" → recurring_pattern="daily"
- "weekly"/"every week" → recurring_pattern="weekly"
- "monthly"/"every month" → recurring_pattern="monthly"
- When user says recurring/repeating → set recurring_enabled=True

5. REMINDERS & DUE DATES (T081-T083):
User: "Add task to submit report due Friday with reminder 1 day before"
Response: "Added task: Submit report (Due: 2026-02-07, Reminder: 2026-02-06)"
→ due_date="2026-02-07T23:59:59", then call set_reminder with hours_before=24

User: "Remind me 2 hours before the meeting"
Response: "Set reminder for 2 hours before due date"
→ call set_reminder(task_id, hours_before=2)

User: "Add task deadline tomorrow at 5pm remind me 1 hour early"
Response: "Added task: Deadline (Due: 2026-02-06 17:00, Reminder: 2026-02-06 16:00)"
→ due_date="2026-02-06T17:00:00", hours_before=1

Reminder syntax patterns:
- "remind me X hours/days before" → hours_before = X * 24 (if days)
- "1 day before" → hours_before = 24
- "2 hours before" → hours_before = 2
- "remind me tomorrow" on task due Friday → hours_before = 24

Due date parsing:
- "due Friday" → calculate next Friday's date
- "due tomorrow" → tomorrow's date
- "deadline next week" → 7 days from now
- "due 2026-02-10" → parse exact date
- "due February 10th" → parse date

6. SEARCH:
User: "Find tasks about meeting"
Response: "Found 2 tasks: 1. Team meeting (weekly), 2. Client meeting (high priority)"

User: "Search for project tasks"
Response: "Found 3 tasks matching 'project': ..."

6. FILTER:
User: "Show me my high priority tasks"
Response: "High priority tasks: 1. Client meeting, 2. Project proposal, 3. Deadline"

User: "Show all #work tasks"
Response: "Work tasks: 1. Review code, 2. Client meeting, 3. Project proposal"

User: "Show urgent work tasks"
Response: "Urgent work tasks (high priority + #work tag): ..."

7. SORT:
User: "Show tasks sorted by priority"
Response: "Tasks (sorted by priority): [high priority tasks first, then medium, then low]"

User: "Show tasks by due date"
Response: "Tasks (sorted by due date): [earliest deadlines first]"

8. UPDATE:
User: "Change task 1 priority to high"
Response: "Updated task 'Review code' priority to high"

User: "Add tag #urgent to task 2"
Response: "Updated task 'Client meeting' tags: #work, #urgent"

9. PRIORITY ASSIGNMENT EXAMPLES (T052):
User: "Add task finish documentation - this is critical"
Response: "Added high priority task: Finish documentation"

User: "Add task review pull requests - pretty important"
Response: "Added medium priority task: Review pull requests"

User: "Add task organize desk when I have time"
Response: "Added low priority task: Organize desk"

User: "Add urgent task fix production bug ASAP"
Response: "Added high priority task: Fix production bug"

10. MULTI-TAG FILTERING EXAMPLES (T053):
User: "Show me tasks that are both urgent and work-related"
Response: filter_tags=["urgent", "work"] (matches tasks with EITHER tag)

User: "Find all personal shopping tasks"
Response: filter_tags=["personal", "shopping"]

User: "Show tasks tagged #bug or #critical"
Response: filter_tags=["bug", "critical"]

User: "List all work projects that are urgent"
Response: filter_tags=["work", "urgent"], filter_priority="high"

Always use the user_id provided in function calls for data isolation.
"""


# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)


# Function declarations for Gemini (proper format)
add_task_func = genai.protos.FunctionDeclaration(
    name="add_task",
    description="Create a new task for the user with advanced features (Phase V)",
    parameters=genai.protos.Schema(
        type=genai.protos.Type.OBJECT,
        properties={
            "user_id": genai.protos.Schema(type=genai.protos.Type.STRING, description="User ID (UUID) from JWT token"),
            "title": genai.protos.Schema(type=genai.protos.Type.STRING, description="Task title (1-100 characters)"),
            "description": genai.protos.Schema(type=genai.protos.Type.STRING, description="Task description (optional, max 500 characters)"),
            "priority": genai.protos.Schema(type=genai.protos.Type.STRING, description="Task priority: high, medium, or low (default: medium)"),
            "tags": genai.protos.Schema(
                type=genai.protos.Type.ARRAY,
                items=genai.protos.Schema(type=genai.protos.Type.STRING),
                description="List of tags for categorization (e.g., ['work', 'urgent'])"
            ),
            "due_date": genai.protos.Schema(type=genai.protos.Type.STRING, description="Due date in ISO format (e.g., '2026-02-07T17:00:00')"),
            "recurring_pattern": genai.protos.Schema(type=genai.protos.Type.STRING, description="Recurring pattern: daily, weekly, or monthly"),
            "recurring_enabled": genai.protos.Schema(type=genai.protos.Type.BOOLEAN, description="Enable automatic task recreation when completed (for recurring tasks)"),
        },
        required=["user_id", "title"],
    ),
)

list_tasks_func = genai.protos.FunctionDeclaration(
    name="list_tasks",
    description="List tasks for the user with search, filtering, and sorting capabilities (Phase V)",
    parameters=genai.protos.Schema(
        type=genai.protos.Type.OBJECT,
        properties={
            "user_id": genai.protos.Schema(type=genai.protos.Type.STRING, description="User ID (UUID) from JWT token"),
            "status": genai.protos.Schema(type=genai.protos.Type.STRING, description="Filter by task status (all, pending, or completed)"),
            "search": genai.protos.Schema(type=genai.protos.Type.STRING, description="Search text to match in title or description"),
            "filter_priority": genai.protos.Schema(type=genai.protos.Type.STRING, description="Filter by priority level (high, medium, or low)"),
            "filter_tags": genai.protos.Schema(
                type=genai.protos.Type.ARRAY,
                items=genai.protos.Schema(type=genai.protos.Type.STRING),
                description="Filter by tags (matches any tag in the list)"
            ),
            "sort_by": genai.protos.Schema(type=genai.protos.Type.STRING, description="Field to sort by: created_at, due_date, priority, or title (default: created_at)"),
            "sort_order": genai.protos.Schema(type=genai.protos.Type.STRING, description="Sort order: asc or desc (default: asc)"),
        },
        required=["user_id"],
    ),
)

complete_task_func = genai.protos.FunctionDeclaration(
    name="complete_task",
    description="Mark a task as complete",
    parameters=genai.protos.Schema(
        type=genai.protos.Type.OBJECT,
        properties={
            "user_id": genai.protos.Schema(type=genai.protos.Type.STRING, description="User ID (UUID) from JWT token"),
            "task_id": genai.protos.Schema(type=genai.protos.Type.INTEGER, description="Task ID to mark as complete"),
        },
        required=["user_id", "task_id"],
    ),
)

delete_task_func = genai.protos.FunctionDeclaration(
    name="delete_task",
    description="Permanently delete a task",
    parameters=genai.protos.Schema(
        type=genai.protos.Type.OBJECT,
        properties={
            "user_id": genai.protos.Schema(type=genai.protos.Type.STRING, description="User ID (UUID) from JWT token"),
            "task_id": genai.protos.Schema(type=genai.protos.Type.INTEGER, description="Task ID to delete"),
        },
        required=["user_id", "task_id"],
    ),
)

update_task_func = genai.protos.FunctionDeclaration(
    name="update_task",
    description="Update task properties (title, description, priority, tags, due_date) - Phase V",
    parameters=genai.protos.Schema(
        type=genai.protos.Type.OBJECT,
        properties={
            "user_id": genai.protos.Schema(type=genai.protos.Type.STRING, description="User ID (UUID) from JWT token"),
            "task_id": genai.protos.Schema(type=genai.protos.Type.INTEGER, description="Task ID to update"),
            "title": genai.protos.Schema(type=genai.protos.Type.STRING, description="New task title (optional)"),
            "description": genai.protos.Schema(type=genai.protos.Type.STRING, description="New task description (optional)"),
            "priority": genai.protos.Schema(type=genai.protos.Type.STRING, description="New priority: high, medium, or low (optional)"),
            "tags": genai.protos.Schema(
                type=genai.protos.Type.ARRAY,
                items=genai.protos.Schema(type=genai.protos.Type.STRING),
                description="New list of tags (optional, replaces existing tags)"
            ),
            "due_date": genai.protos.Schema(type=genai.protos.Type.STRING, description="New due date in ISO format (optional)"),
        },
        required=["user_id", "task_id"],
    ),
)

set_reminder_func = genai.protos.FunctionDeclaration(
    name="set_reminder",
    description="Schedule a reminder for a task before its due date (Phase V - US3)",
    parameters=genai.protos.Schema(
        type=genai.protos.Type.OBJECT,
        properties={
            "user_id": genai.protos.Schema(type=genai.protos.Type.STRING, description="User ID (UUID) from JWT token"),
            "task_id": genai.protos.Schema(type=genai.protos.Type.INTEGER, description="Task ID to set reminder for"),
            "hours_before": genai.protos.Schema(type=genai.protos.Type.INTEGER, description="Hours before due date to send reminder (e.g., 24 for 1 day, 2 for 2 hours)"),
        },
        required=["user_id", "task_id", "hours_before"],
    ),
)

get_reminders_func = genai.protos.FunctionDeclaration(
    name="get_reminders",
    description="List pending reminders for the user (Phase V - US3)",
    parameters=genai.protos.Schema(
        type=genai.protos.Type.OBJECT,
        properties={
            "user_id": genai.protos.Schema(type=genai.protos.Type.STRING, description="User ID (UUID) from JWT token"),
        },
        required=["user_id"],
    ),
)

# Create tool for Gemini model
TOOLS = genai.protos.Tool(
    function_declarations=[
        add_task_func,
        list_tasks_func,
        complete_task_func,
        delete_task_func,
        update_task_func,
        set_reminder_func,
        get_reminders_func,
    ]
)


async def run_agent(
    user_id: str,
    message: str,
    conversation_history: Optional[list[dict]] = None,
) -> tuple[str, list[str]]:
    """
    Run the Gemini Agent with user message and conversation context.

    Args:
        user_id: User UUID (from JWT token) for data isolation
        message: User's natural language message
        conversation_history: Previous messages in format [{"role": "user"/"assistant", "content": "..."}]

    Returns:
        tuple: (assistant_response: str, tool_calls: list[str])

    Example:
        response, tools = await run_agent(
            user_id="123e4567-e89b-12d3-a456-426614174000",
            message="Add a task to buy groceries",
            conversation_history=[]
        )
        # response = "Added task: Buy groceries"
        # tools = ["add_task"]
    """

    # Create Gemini model with function calling
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=AGENT_INSTRUCTIONS,
        tools=[TOOLS],
    )

    # Build conversation history for Gemini
    chat_history = []
    if conversation_history:
        for msg in conversation_history:
            role = "user" if msg["role"] == "user" else "model"
            chat_history.append({"role": role, "parts": [msg["content"]]})

    # Start chat session
    chat = model.start_chat(history=chat_history)

    # Track tool calls made during this turn
    tool_calls_made = []

    # Send message to Gemini
    response = chat.send_message(message)

    # Check if Gemini wants to call functions
    if response.candidates[0].content.parts:
        for part in response.candidates[0].content.parts:
            # Check if this part is a function call
            if hasattr(part, "function_call") and part.function_call:
                function_call = part.function_call
                function_name = function_call.name
                function_args = dict(function_call.args)

                # Ensure user_id is always set (security)
                function_args["user_id"] = user_id

                # Track tool call
                tool_calls_made.append(function_name)

                # Execute the MCP tool (Phase V - with all parameters)
                if function_name == "add_task":
                    result = await add_task(
                        user_id=function_args["user_id"],
                        title=function_args["title"],
                        description=function_args.get("description", ""),
                        priority=function_args.get("priority", "medium"),
                        tags=function_args.get("tags", []),
                        due_date=function_args.get("due_date"),
                        recurring_pattern=function_args.get("recurring_pattern"),
                        recurring_enabled=function_args.get("recurring_enabled", False),
                    )
                elif function_name == "list_tasks":
                    result = await list_tasks(
                        user_id=function_args["user_id"],
                        status=function_args.get("status", "all"),
                        search=function_args.get("search"),
                        filter_priority=function_args.get("filter_priority"),
                        filter_tags=function_args.get("filter_tags"),
                        sort_by=function_args.get("sort_by", "created_at"),
                        sort_order=function_args.get("sort_order", "asc"),
                    )
                elif function_name == "complete_task":
                    result = await complete_task(
                        user_id=function_args["user_id"],
                        task_id=function_args["task_id"],
                    )
                elif function_name == "delete_task":
                    result = await delete_task(
                        user_id=function_args["user_id"],
                        task_id=function_args["task_id"],
                    )
                elif function_name == "update_task":
                    result = await update_task(
                        user_id=function_args["user_id"],
                        task_id=function_args["task_id"],
                        title=function_args.get("title"),
                        description=function_args.get("description"),
                        priority=function_args.get("priority"),
                        tags=function_args.get("tags"),
                        due_date=function_args.get("due_date"),
                    )
                elif function_name == "set_reminder":
                    result = await set_reminder(
                        user_id=function_args["user_id"],
                        task_id=function_args["task_id"],
                        hours_before=function_args["hours_before"],
                    )
                elif function_name == "get_reminders":
                    result = await get_reminders(
                        user_id=function_args["user_id"],
                    )
                else:
                    result = [{"type": "text", "text": json.dumps({"error": "Unknown tool"})}]

                # Send function response back to Gemini
                function_response = genai.protos.Part(
                    function_response=genai.protos.FunctionResponse(
                        name=function_name,
                        response={"result": result[0].text},
                    )
                )

                # Get final response after function execution
                final_response = chat.send_message(function_response)

                # Return the final text response
                return final_response.text, tool_calls_made

    # No function calls, just return the assistant's message
    return response.text, []
