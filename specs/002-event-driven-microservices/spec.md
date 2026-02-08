# Feature Specification: Advanced Cloud-Native Todo Chatbot - Phase V

**Feature Branch**: `002-event-driven-microservices`
**Created**: 2026-02-05
**Status**: Draft
**Input**: User description: "Advanced Cloud-Native Todo Chatbot Phase V - Event-Driven Microservices Architecture with advanced task management features, event-driven architecture, and cloud deployment"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Advanced Task Management (Priority: P1)

Users need to organize and prioritize their tasks more effectively with priorities, tags, search, filtering, and sorting capabilities to manage increasing task complexity.

**Why this priority**: Core feature enhancement that provides immediate value to existing users. Foundation for all other Phase V features.

**Independent Test**: Can be fully tested by creating tasks with different priorities and tags, then verifying search, filter, and sort operations work correctly. Delivers standalone value even without event-driven architecture.

**Acceptance Scenarios**:

1. **Given** a user wants to create an important work task, **When** they tell the chatbot "Add high priority task to finish project proposal with tag #work", **Then** the task is created with priority="high" and tags=["work"]

2. **Given** a user has 20 tasks with various priorities, **When** they ask "Show me my high priority tasks", **Then** only tasks with priority="high" are displayed

3. **Given** a user has tasks tagged with #work, #personal, and #urgent, **When** they request "Show all #work tasks", **Then** only tasks containing the "work" tag are shown

4. **Given** a user has many tasks, **When** they search "meeting", **Then** all tasks with "meeting" in title or description are returned

5. **Given** a user wants to see tasks by importance, **When** they ask to sort by priority, **Then** tasks are displayed ordered as high→medium→low

---

### User Story 2 - Recurring Task Automation (Priority: P2)

Users need recurring tasks (daily, weekly, monthly) to be automatically recreated when completed, eliminating manual recreation of routine tasks.

**Why this priority**: High-value automation feature that requires event-driven infrastructure. Builds on P1 foundation.

**Independent Test**: Can be tested by creating a weekly recurring task, marking it complete, and verifying that a new instance is automatically created for the next week. Delivers clear value as task automation.

**Acceptance Scenarios**:

1. **Given** a user wants a weekly team meeting task, **When** they say "Create weekly task for team meeting every Monday at 10am", **Then** a recurring task is created with due_date set to next Monday 10:00 and pattern="weekly"

2. **Given** a recurring task exists for Monday, **When** the user completes it on Monday, **Then** a new task is automatically created for the following Monday with identical properties

3. **Given** a daily standup task, **When** completed today, **Then** a new task appears for tomorrow at the same time

4. **Given** a monthly report task, **When** completed, **Then** next month's task is created automatically with a 30-day interval

---

### User Story 3 - Task Reminders and Due Dates (Priority: P2)

Users need reminders before task deadlines to ensure important tasks aren't forgotten, with configurable reminder times.

**Why this priority**: Complements recurring tasks and provides proactive task management. Requires event-driven notification service.

**Independent Test**: Can be tested by creating a task due Friday with a reminder 1 day before, then verifying the reminder is sent on Thursday. Delivers standalone reminder value.

**Acceptance Scenarios**:

1. **Given** a user has a task due Friday, **When** they say "Add task 'Submit report' due Friday with reminder 1 day before", **Then** task is created with due_date=Friday and reminder scheduled for Thursday

2. **Given** a reminder time has arrived, **When** the system checks pending reminders, **Then** a notification is sent to the user about the upcoming deadline

3. **Given** a task with multiple hour reminder, **When** user requests "Remind me 2 hours before the meeting", **Then** reminder is scheduled for 2 hours before the due time

4. **Given** a reminder has been sent, **When** checking reminder status, **Then** the reminder shows as "sent" with timestamp

---

### User Story 4 - Complete Event History and Audit (Priority: P3)

System administrators and power users need complete visibility into all task operations for compliance, analytics, and debugging purposes.

**Why this priority**: Important for enterprise use but not essential for initial user value. Leverages event-driven architecture automatically.

**Independent Test**: Can be tested by performing various task operations, then querying the audit log to verify all events are captured with full details. Delivers audit trail value.

**Acceptance Scenarios**:

1. **Given** any task operation occurs (create, update, complete, delete), **When** checking the audit log, **Then** an event entry exists with event type, timestamp, user, and full task data

2. **Given** a user wants to see their task history, **When** querying audit logs for their user ID, **Then** all their task events are returned in chronological order

3. **Given** multiple task updates, **When** viewing audit trail for a specific task, **Then** complete modification history is available

---

### User Story 5 - Cloud-Scale Production Deployment (Priority: P4)

Development teams need the application deployed to cloud Kubernetes with proper CI/CD, monitoring, and scalability for production use.

**Why this priority**: Infrastructure concern that enables production deployment. Critical for final delivery but not end-user feature.

**Independent Test**: Can be tested by deploying to cloud cluster, verifying public URL accessibility, checking auto-scaling works, and validating CI/CD pipeline deploys changes automatically. Delivers production-ready infrastructure.

**Acceptance Scenarios**:

1. **Given** code is pushed to main branch, **When** GitHub Actions triggers, **Then** all services are built, tested, and deployed to cloud automatically

2. **Given** application is running in cloud, **When** accessing public URL, **Then** full application functionality works identically to local deployment

3. **Given** increased load, **When** monitoring pod resources, **Then** Kubernetes automatically scales services as needed

4. **Given** a service failure, **When** Kubernetes detects unhealthy pod, **Then** pod is automatically restarted and traffic is rerouted

---

### Edge Cases

- What happens when a recurring task is completed before its due date?
  **Expected**: Next occurrence should still be based on original schedule, not completion time

- How does system handle reminder for a task that was deleted?
  **Expected**: Reminder should be automatically deleted via database cascade (ON DELETE CASCADE)

- What happens if multiple users complete the same recurring task simultaneously?
  **Expected**: Single replica for recurring service prevents duplicate creation; use event_id for idempotency

- How does system behave when Kafka is temporarily unavailable?
  **Expected**: Task operations succeed in database; events queue and publish when Kafka recovers (built-in retry)

- What happens when a user creates 1000 high priority tasks?
  **Expected**: System handles gracefully with pagination; queries remain performant with proper indexes

- How does filtering work when a task has multiple tags and user filters by multiple tags?
  **Expected**: Tags filter uses ANY match (task with ["work", "urgent"] matches filter ["work"])

- What happens when due_date is in the past?
  **Expected**: System accepts it; user can track overdue tasks; no automatic adjustments

- How does monthly recurring pattern handle months with different day counts (e.g., Jan 31)?
  **Expected**: Uses 30-day approximation; user can manually adjust if needed

## Requirements *(mandatory)*

### Functional Requirements

**Advanced Task Management (Part A)**:

- **FR-001**: System MUST support task priorities with exactly three levels: high, medium, and low
- **FR-002**: System MUST allow users to assign multiple tags to tasks for categorization
- **FR-003**: System MUST provide full-text search across task titles and descriptions (case-insensitive)
- **FR-004**: System MUST support filtering tasks by priority, tags (any match), and completion status simultaneously
- **FR-005**: System MUST support sorting tasks by created date, due date, priority, or title in ascending/descending order
- **FR-006**: System MUST handle priority-based sorting with order: high → medium → low
- **FR-007**: System MUST allow users to update task properties (title, description, priority, tags, due date)
- **FR-008**: AI chatbot MUST understand natural language for priority assignment (e.g., "add high priority task")
- **FR-009**: AI chatbot MUST understand tag syntax with # prefix (e.g., "tag this as #urgent")
- **FR-010**: System MUST persist all task properties across sessions

**Recurring Tasks**:

- **FR-011**: System MUST support three recurring patterns: daily, weekly, and monthly
- **FR-012**: System MUST automatically create next task occurrence when a recurring task is completed
- **FR-013**: System MUST preserve all task properties (title, description, priority, tags) in next occurrence
- **FR-014**: System MUST calculate next occurrence as: daily (+1 day), weekly (+7 days), monthly (+30 days)
- **FR-015**: System MUST maintain parent-child relationship between original and recurring task instances
- **FR-016**: Users MUST be able to enable/disable recurring behavior on tasks
- **FR-017**: AI chatbot MUST understand recurring task intent (e.g., "weekly task for team meeting")

**Due Dates and Reminders**:

- **FR-018**: System MUST allow users to set due dates on tasks with date and time
- **FR-019**: System MUST allow users to schedule reminders before task due dates
- **FR-020**: System MUST support reminder scheduling in hours before due time
- **FR-021**: System MUST check for pending reminders periodically (every 5 minutes)
- **FR-022**: System MUST send notifications when reminder time arrives
- **FR-023**: System MUST mark reminders as "sent" after delivery to prevent duplicates
- **FR-024**: System MUST store reminder delivery timestamp for audit trail
- **FR-025**: AI chatbot MUST understand due date and reminder intent (e.g., "due Friday with reminder 1 day before")

**Event-Driven Architecture**:

- **FR-026**: System MUST publish events for all task state changes (created, updated, completed, deleted)
- **FR-027**: System MUST publish events for reminder scheduling
- **FR-028**: Each event MUST include unique event_id, event_type, timestamp, user_id, and complete task data
- **FR-029**: System MUST ensure events are delivered to all subscribed services
- **FR-030**: System MUST handle event processing failures with retry logic
- **FR-031**: System MUST guarantee idempotent event processing (processing same event twice produces same result)
- **FR-032**: System MUST partition events by user_id to maintain ordering per user

**Microservices**:

- **FR-033**: System MUST include notification service that consumes reminder events
- **FR-034**: System MUST include recurring task service that consumes task completion events
- **FR-035**: System MUST include audit service that logs all task events
- **FR-036**: All services MUST be independently deployable and scalable
- **FR-037**: Services MUST communicate only via events, not direct calls
- **FR-038**: Services MUST expose health check endpoints for monitoring
- **FR-039**: Recurring task service MUST run as single replica to prevent duplicate task creation

**Data Persistence**:

- **FR-040**: System MUST extend existing tasks table with new columns for Phase V features
- **FR-041**: System MUST create new reminders table for reminder scheduling
- **FR-042**: System MUST create new audit_log table for event history
- **FR-043**: System MUST maintain referential integrity between tasks and reminders (cascade delete)
- **FR-044**: System MUST create database indexes for query performance (priority, tags, due_date, event lookups)
- **FR-045**: System MUST store events with JSONB data type for flexible querying

**Cloud Deployment**:

- **FR-046**: System MUST be deployable to managed Kubernetes services (DigitalOcean, Google Cloud, or Azure)
- **FR-047**: System MUST use managed message streaming service (Redpanda Cloud or equivalent)
- **FR-048**: System MUST include automated CI/CD pipeline for continuous deployment
- **FR-049**: System MUST support horizontal scaling for all services except recurring task service
- **FR-050**: System MUST be accessible via public URL/LoadBalancer
- **FR-051**: System MUST include health checks and readiness probes for auto-healing
- **FR-052**: System MUST log all operations for monitoring and debugging

### Key Entities *(include if feature involves data)*

- **Task (Extended)**: Represents a user's task with enhanced properties
  - Existing: id, user_id, title, description, is_complete, created_at, updated_at
  - New: priority (high/medium/low), tags (array of strings), due_date, recurring_pattern (daily/weekly/monthly), recurring_enabled (boolean), parent_task_id (reference to original task)

- **Reminder**: Represents a scheduled reminder for a task
  - Properties: id, task_id (reference), user_id, remind_at (timestamp), sent (boolean), sent_at (timestamp), notification_method

- **Audit Log Entry**: Represents an immutable event record
  - Properties: id, event_id (unique), event_type, user_id, task_id (optional), event_data (complete event JSON), timestamp

- **Event**: Represents a state change message
  - Properties: event_id (UUID), event_type (task.created/updated/completed/deleted or reminder.scheduled), timestamp, user_id, task_id, task_data (complete task state)

## Success Criteria *(mandatory)*

### Measurable Outcomes

**Feature Functionality**:

- **SC-001**: Users can create tasks with priority, tags, due dates, and recurring patterns in a single conversational command
- **SC-002**: Users can find specific tasks in under 5 seconds using search, filter, and sort operations
- **SC-003**: Recurring tasks are automatically recreated within 1 minute of completion
- **SC-004**: Reminders are delivered within 1 minute of scheduled reminder time
- **SC-005**: AI chatbot correctly interprets 95% of natural language commands for new features

**System Performance**:

- **SC-006**: System handles 10,000 tasks per user without query performance degradation
- **SC-007**: Event processing latency is under 2 seconds from publish to consumer processing
- **SC-008**: All services can scale from 1 to 10 replicas without configuration changes
- **SC-009**: System maintains 99.9% uptime in cloud deployment

**Data Integrity**:

- **SC-010**: Zero event loss under normal operations (all published events are consumed and processed)
- **SC-011**: No duplicate recurring tasks created under any circumstances
- **SC-012**: Complete audit trail exists for 100% of task operations

**Deployment and Operations**:

- **SC-013**: Code changes deploy to production within 15 minutes via automated CI/CD
- **SC-014**: System self-heals from service failures within 2 minutes (automatic pod restart)
- **SC-015**: Application is accessible via public URL with zero manual deployment steps
- **SC-016**: All logs are centrally accessible for debugging (via kubectl logs or equivalent)

**User Experience**:

- **SC-017**: Users complete advanced task operations (priority, tags, recurring, reminders) on first attempt without additional clarification
- **SC-018**: Task organization improvements reduce time to find specific tasks by 60% compared to basic task list
- **SC-019**: Recurring task automation eliminates 100% of manual recurring task recreation
- **SC-020**: Users receive reminder notifications before missing important deadlines

### Assumptions

1. **Infrastructure**: Assumes users have access to cloud provider (DigitalOcean, GCP, or Azure) with Kubernetes support and free tier credits
2. **Message Streaming**: Assumes Redpanda Cloud free tier (10GB storage, 10MB/s throughput) is sufficient for Phase V workload
3. **Database**: Assumes existing Neon PostgreSQL database can be extended with new tables and columns without migration issues
4. **Event Ordering**: Assumes PostgreSQL arrays support overlap operations for tag filtering
5. **Notification Method**: Assumes console logging is acceptable for MVP reminders (email/push notifications are future enhancements)
6. **Monthly Recurrence**: Assumes 30-day approximation is acceptable for monthly recurring tasks (not calendar-month aware)
7. **Time Zones**: Assumes all timestamps use UTC; timezone conversion is handled by frontend if needed
8. **Authentication**: Assumes existing Phase IV JWT authentication continues to work without changes
9. **Local Testing**: Assumes developers can run Minikube or Docker Desktop for local Kubernetes testing
10. **Event Replay**: Assumes Kafka/Redpanda 7-day retention is sufficient; no infinite event history required

### Dependencies

**External Services**:
- Cloud Kubernetes provider (DOKS, GKE, or AKS) for production deployment
- Redpanda Cloud or managed Kafka service for event streaming
- Neon PostgreSQL (existing) for data persistence
- GitHub Actions for CI/CD pipeline

**Phase IV Foundation**:
- Existing Next.js frontend with ChatKit UI
- Existing FastAPI backend with OpenAI Agents SDK
- Existing MCP server with task tools
- Existing database schema (tasks, messages tables)
- Existing JWT authentication
- Existing Kubernetes manifests

**Development Tools**:
- Docker/Docker Desktop for containerization
- Minikube or Docker Desktop Kubernetes for local testing
- kubectl CLI for Kubernetes management
- Optional: Dapr runtime for infrastructure abstraction

### Out of Scope (Phase V)

- Email or push notification integration (console logging only)
- WebSocket real-time updates (event published but no consumer yet)
- Advanced analytics dashboard for audit events
- Mobile app development
- Advanced search (Elasticsearch/full-text indexing)
- Rate limiting or API versioning
- GraphQL API
- Multi-region deployment or disaster recovery
- Custom reminder schedules (only hours-before supported)
- Calendar-aware monthly recurrence (uses 30-day approximation)
- Timezone-aware scheduling (all times in UTC)
- Bulk task operations (import/export)
- Task templates or saved filters
- Collaboration features (shared tasks, assignments)

## Three-Part Implementation Strategy

Phase V is intentionally structured as three sequential implementation parts:

**Part A: Advanced Features (Foundation)**
- Duration: 8-10 hours
- Deliverable: Enhanced task management working locally
- Focus: Database schema, MCP tools, AI agent training
- Testing: Local FastAPI + PostgreSQL
- **Go/No-Go Criteria**: All FR-001 through FR-010, FR-011 through FR-017, FR-018 through FR-025 validated

**Part B: Event-Driven Architecture (Core)**
- Duration: 10-12 hours
- Deliverable: Full event-driven system on local Kubernetes
- Focus: Kafka setup, event publishing, 3 microservices, Dapr integration
- Testing: Local Minikube + Redpanda container
- **Go/No-Go Criteria**: All FR-026 through FR-039, FR-040 through FR-045 validated; end-to-end event flow working

**Part C: Cloud Deployment (Production)**
- Duration: 8-10 hours
- Deliverable: Production-ready cloud deployment
- Focus: Cloud cluster, Redpanda Cloud, CI/CD pipeline, public URL
- Testing: Cloud Kubernetes with managed services
- **Go/No-Go Criteria**: All FR-046 through FR-052 validated; public application accessible and scalable

**Rationale**: Sequential implementation validates each architectural layer before adding complexity. Part A proves features work, Part B proves event-driven architecture works locally, Part C proves production deployment works. Each part is independently valuable and testable.
