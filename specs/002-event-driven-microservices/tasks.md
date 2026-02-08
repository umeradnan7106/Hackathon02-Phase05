---
description: "Task breakdown for Phase V Event-Driven Microservices implementation"
---

# Tasks: Event-Driven Microservices Architecture (Phase V)

**Input**: Design documents from `/specs/002-event-driven-microservices/`
**Prerequisites**: spec.md, plan.md
**Branch**: `002-event-driven-microservices`

**Three-Part Implementation Strategy**:
- **Part A**: Advanced Features (US1, US2, US3) - Local development
- **Part B**: Event-Driven Architecture (US4) - Local Kubernetes
- **Part C**: Cloud Deployment (US5) - Production cloud

**Tests**: Tests are OPTIONAL unless explicitly requested. Focus on manual validation via acceptance scenarios.

---

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story label (US1-US5) for user story phases only
- **NO story labels** for Setup and Foundational phases

---

## Phase 1: Setup - Project Initialization

**Purpose**: Database preparation and dependency updates for Part A

- [ ] T001 Verify PostgreSQL database schema and current state in backend/database.py
- [ ] T002 [P] Create migrations directory at backend/migrations/
- [ ] T003 [P] Add new dependencies to backend/pyproject.toml (aiokafka, dapr-sdk, python-dateutil)

**Checkpoint**: Setup complete - ready for database migrations

---

## Phase 2: Foundational - Database Schema & Core Infrastructure

**Purpose**: Extend database schema and models for all Phase V features

**⚠️ CRITICAL**: This phase BLOCKS all user story implementation

### Database Migrations (Part A Foundation)

- [ ] T004 Create backend/migrations/001_add_advanced_features.sql with ALTER TABLE tasks ADD COLUMN priority
- [ ] T005 Add tags column (TEXT[] array) to tasks table in 001_add_advanced_features.sql
- [ ] T006 Add due_date column (TIMESTAMP) to tasks table in 001_add_advanced_features.sql
- [ ] T007 Add recurring_pattern column (VARCHAR) to tasks table in 001_add_advanced_features.sql
- [ ] T008 Add recurring_enabled column (BOOLEAN DEFAULT FALSE) to tasks table in 001_add_advanced_features.sql
- [ ] T009 Add parent_task_id column (INTEGER FOREIGN KEY) to tasks table in 001_add_advanced_features.sql
- [ ] T010 Create indexes on priority, due_date, tags in 001_add_advanced_features.sql
- [ ] T011 Create backend/migrations/002_create_reminder_audit_tables.sql with CREATE TABLE reminders
- [ ] T012 Define reminders table columns (id, task_id FK, user_id, remind_at, sent, sent_at, notification_method) in 002_create_reminder_audit_tables.sql
- [ ] T013 Define audit_log table with columns (id, event_id UNIQUE, event_type, user_id, task_id, event_data JSONB, timestamp) in 002_create_reminder_audit_tables.sql
- [ ] T014 Add indexes on reminders (task_id, remind_at, sent) and audit_log (event_id, user_id, task_id) in 002_create_reminder_audit_tables.sql
- [ ] T015 Add CASCADE DELETE constraints from reminders to tasks in 002_create_reminder_audit_tables.sql
- [ ] T016 Run migration 001_add_advanced_features.sql against Neon PostgreSQL database
- [ ] T017 Run migration 002_create_reminder_audit_tables.sql against Neon PostgreSQL database
- [ ] T018 Verify all new columns and tables exist with correct types and constraints

### Core Models (Part A Foundation)

- [ ] T019 Extend Task model in backend/models.py with priority field (Optional[str], validate high/medium/low)
- [ ] T020 Add tags field (Optional[List[str]]) to Task model in backend/models.py
- [ ] T021 Add due_date field (Optional[datetime]) to Task model in backend/models.py
- [ ] T022 Add recurring_pattern field (Optional[str]) to Task model in backend/models.py
- [ ] T023 Add recurring_enabled field (Optional[bool], default False) to Task model in backend/models.py
- [ ] T024 Add parent_task_id field (Optional[int]) to Task model in backend/models.py
- [ ] T025 [P] Create Reminder model in backend/models.py (id, task_id, user_id, remind_at, sent, sent_at, notification_method)
- [ ] T026 [P] Create AuditLog model in backend/models.py (id, event_id, event_type, user_id, task_id, event_data, timestamp)
- [ ] T027 Add SQLModel relationships between Task and Reminder (cascade delete) in backend/models.py
- [ ] T028 Add validation to Task model for priority values (high/medium/low only) in backend/models.py

**Checkpoint**: Foundation ready - database schema complete, models defined. User story implementation can begin.

---

## Phase 3: User Story 1 - Advanced Task Management (Priority: P1)

**Goal**: Enable task priorities, tags, search, filtering, and sorting for better task organization

**Independent Test**: Create tasks with different priorities/tags, verify search, filter, and sort operations work correctly

### MCP Tool Enhancements for US1

- [ ] T029 [US1] Update add_task tool in backend/mcp_server.py to accept priority parameter
- [ ] T030 [US1] Update add_task tool to accept tags parameter (array of strings) in backend/mcp_server.py
- [ ] T031 [US1] Update add_task tool to accept due_date parameter (ISO string) in backend/mcp_server.py
- [ ] T032 [US1] Add priority validation (high/medium/low) to add_task tool in backend/mcp_server.py
- [ ] T033 [US1] Update add_task database insert to include new fields in backend/mcp_server.py
- [ ] T034 [US1] Update list_tasks tool to accept search parameter (full-text on title/description) in backend/mcp_server.py
- [ ] T035 [US1] Add filter_priority parameter to list_tasks tool in backend/mcp_server.py
- [ ] T036 [US1] Add filter_tags parameter (array, ANY match) to list_tasks tool in backend/mcp_server.py
- [ ] T037 [US1] Add sort_by parameter (created_at/due_date/priority/title) to list_tasks tool in backend/mcp_server.py
- [ ] T038 [US1] Add sort_order parameter (asc/desc) to list_tasks tool in backend/mcp_server.py
- [ ] T039 [US1] Implement search query with ILIKE on title and description in list_tasks in backend/mcp_server.py
- [ ] T040 [US1] Implement priority filter using WHERE clause in list_tasks in backend/mcp_server.py
- [ ] T041 [US1] Implement tags filter using PostgreSQL array overlap operator (&&) in list_tasks in backend/mcp_server.py
- [ ] T042 [US1] Implement sorting with custom priority order (high=1, medium=2, low=3) in list_tasks in backend/mcp_server.py
- [ ] T043 [US1] Update list_tasks response to include all new task fields in backend/mcp_server.py
- [ ] T044 [US1] Create update_task tool in backend/mcp_server.py to modify task properties
- [ ] T045 [US1] Add parameters to update_task (title, description, priority, tags, due_date) in backend/mcp_server.py
- [ ] T046 [US1] Implement partial update logic (only update provided fields) in update_task in backend/mcp_server.py
- [ ] T047 [US1] Return updated task with all fields in update_task in backend/mcp_server.py

### AI Agent Training for US1

- [ ] T048 [US1] Update AI agent instructions in backend/agent.py to understand priority keywords (high/important/urgent)
- [ ] T049 [US1] Add tag syntax examples (#work, #personal, #urgent) to agent instructions in backend/agent.py
- [ ] T050 [US1] Add search command examples to agent instructions in backend/agent.py
- [ ] T051 [US1] Add filter/sort command examples to agent instructions in backend/agent.py
- [ ] T052 [US1] Update agent examples to demonstrate priority assignment in backend/agent.py
- [ ] T053 [US1] Add agent examples for multi-tag filtering in backend/agent.py

### Manual Validation for US1

- [ ] T054 [US1] Test: Create task with "Add high priority task to finish project proposal with tag #work"
- [ ] T055 [US1] Test: Verify task created with priority="high" and tags=["work"]
- [ ] T056 [US1] Test: Create 20 tasks with various priorities (high/medium/low)
- [ ] T057 [US1] Test: Request "Show me my high priority tasks" and verify filtering
- [ ] T058 [US1] Test: Create tasks with #work, #personal, #urgent tags
- [ ] T059 [US1] Test: Request "Show all #work tasks" and verify tag filtering
- [ ] T060 [US1] Test: Search "meeting" and verify all tasks with "meeting" in title/description are returned
- [ ] T061 [US1] Test: Sort by priority and verify order is high→medium→low
- [ ] T062 [US1] Test: Update task priority from medium to high and verify change persists

**Checkpoint US1**: Advanced task management complete - priorities, tags, search, filter, sort all working

---

## Phase 4: User Story 2 - Recurring Task Automation (Priority: P2)

**Goal**: Automatically recreate recurring tasks when completed

**Independent Test**: Create weekly recurring task, mark complete, verify next occurrence auto-created

### MCP Tool Extensions for US2

- [ ] T063 [US2] Update add_task tool to accept recurring_pattern parameter (daily/weekly/monthly) in backend/mcp_server.py
- [ ] T064 [US2] Update add_task tool to accept recurring_enabled boolean parameter in backend/mcp_server.py
- [ ] T065 [US2] Add validation for recurring_pattern (only daily/weekly/monthly allowed) in backend/mcp_server.py
- [ ] T066 [US2] Store recurring fields in database when creating task in backend/mcp_server.py

### AI Agent Training for US2

- [ ] T067 [US2] Add recurring task examples to agent instructions ("weekly task for team meeting") in backend/agent.py
- [ ] T068 [US2] Add pattern recognition for daily/weekly/monthly keywords in agent instructions in backend/agent.py
- [ ] T069 [US2] Add examples for combining recurring with priority and tags in backend/agent.py

### Manual Validation for US2 (Without Event-Driven - Placeholder)

- [ ] T070 [US2] Test: Create recurring task with "Create weekly task for team meeting every Monday at 10am"
- [ ] T071 [US2] Test: Verify task created with recurring_pattern="weekly" and recurring_enabled=true
- [ ] T072 [US2] Test: Mark recurring task as complete
- [ ] T073 [US2] Document: Note that auto-creation requires Part B event-driven infrastructure
- [ ] T074 [US2] Document: Add placeholder note in backend/mcp_server.py complete_task tool for future event publishing

**Checkpoint US2**: Recurring task configuration complete - auto-creation ready for Part B integration

---

## Phase 5: User Story 3 - Task Reminders and Due Dates (Priority: P2)

**Goal**: Schedule reminders before task deadlines

**Independent Test**: Create task with reminder 1 day before due date, verify reminder scheduled correctly

### MCP Tool Extensions for US3

- [ ] T075 [US3] Create set_reminder tool in backend/mcp_server.py
- [ ] T076 [US3] Add parameters to set_reminder (task_id, hours_before, due_date) in backend/mcp_server.py
- [ ] T077 [US3] Calculate remind_at timestamp (due_date - hours_before) in set_reminder in backend/mcp_server.py
- [ ] T078 [US3] Insert reminder record into reminders table in set_reminder in backend/mcp_server.py
- [ ] T079 [US3] Return reminder confirmation with remind_at timestamp in set_reminder in backend/mcp_server.py
- [ ] T080 [US3] Add get_reminders tool to list pending reminders in backend/mcp_server.py

### AI Agent Training for US3

- [ ] T081 [US3] Add reminder syntax examples to agent instructions ("remind me 1 day before") in backend/agent.py
- [ ] T082 [US3] Add due date parsing examples (Friday, tomorrow, specific dates) in backend/agent.py
- [ ] T083 [US3] Add examples for hours-before syntax (2 hours, 1 day) in backend/agent.py

### Manual Validation for US3 (Without Event-Driven - Placeholder)

- [ ] T084 [US3] Test: Create task "Submit report due Friday with reminder 1 day before"
- [ ] T085 [US3] Test: Verify task created with due_date set to Friday
- [ ] T086 [US3] Test: Verify reminder record created with remind_at = Thursday
- [ ] T087 [US3] Test: Query reminders table and verify reminder exists with sent=false
- [ ] T088 [US3] Document: Note that reminder delivery requires Part B notification service

**Checkpoint US3**: Reminder scheduling complete - notification delivery ready for Part B integration

**Checkpoint Part A**: All advanced features implemented - US1, US2, US3 foundations complete. Ready for Part B event-driven architecture.

---

## Phase 6: User Story 4 - Event-Driven Architecture (Priority: P3)

**Goal**: Complete event history, audit log, and automatic recurring task creation via microservices

**Independent Test**: Perform task operations, verify all events in audit log; complete recurring task, verify next created

### Part B Setup - Event Infrastructure

- [ ] T089 [US4] Create k8s/dapr-components/ directory for Dapr component definitions
- [ ] T090 [US4] Create k8s/dapr-components/kafka-pubsub.yaml with Redpanda broker configuration
- [ ] T091 [US4] Define Kafka topics (task-events, reminders, task-updates) in kafka-pubsub.yaml
- [ ] T092 [US4] Create k8s/dapr-components/statestore.yaml for Redis state management
- [ ] T093 [US4] Create k8s/dapr-components/cron-binding.yaml for reminder checks (every 5 minutes)
- [ ] T094 [US4] Create k8s/dapr-components/secrets.yaml for database credentials
- [ ] T095 [US4] Create k8s/dapr-config.yaml with global Dapr configuration
- [ ] T096 [US4] Create k8s/redpanda-deployment.yaml for local Kafka deployment
- [ ] T097 [US4] Create k8s/redpanda-service.yaml (ClusterIP on port 9092)
- [ ] T098 [US4] Update k8s/configmap.yaml with Kafka broker URLs

### Event Publishing in Backend

- [ ] T099 [US4] Create backend/kafka_publisher.py with Dapr Pub/Sub HTTP client
- [ ] T100 [US4] Implement publish_event function with event_id, event_type, user_id, task_data parameters in backend/kafka_publisher.py
- [ ] T101 [US4] Add event schema with required fields (event_id UUID, timestamp, event_type, user_id) in backend/kafka_publisher.py
- [ ] T102 [US4] Add error handling and retry logic for event publishing in backend/kafka_publisher.py
- [ ] T103 [US4] Update backend/mcp_server.py add_task to publish "task.created" event after insert
- [ ] T104 [US4] Update backend/mcp_server.py update_task to publish "task.updated" event after update
- [ ] T105 [US4] Update backend/mcp_server.py complete_task to publish "task.completed" event after completion
- [ ] T106 [US4] Add delete_task tool to backend/mcp_server.py with "task.deleted" event publishing
- [ ] T107 [US4] Update set_reminder tool to publish "reminder.scheduled" event in backend/mcp_server.py
- [ ] T108 [US4] Add Dapr annotations to k8s/backend-deployment.yaml (app-id: todo-backend, app-port: 8000)
- [ ] T109 [US4] Update backend/Dockerfile to ensure compatibility with Dapr sidecar

### Notification Service (Microservice 1)

- [ ] T110 [P] [US4] Create notification-service/ directory
- [ ] T111 [P] [US4] Create notification-service/pyproject.toml with dependencies (fastapi, sqlmodel, dapr-sdk, psycopg2-binary)
- [ ] T112 [P] [US4] Create notification-service/main.py with FastAPI app
- [ ] T113 [US4] Add Dapr subscription endpoint for "reminder.scheduled" events in notification-service/main.py
- [ ] T114 [US4] Create notification-service/handlers.py with reminder event handler
- [ ] T115 [US4] Implement handler logic to extract reminder data from event in notification-service/handlers.py
- [ ] T116 [US4] Create notification-service/notifier.py with notification delivery logic
- [ ] T117 [US4] Implement console logging notification method in notification-service/notifier.py
- [ ] T118 [US4] Create notification-service/database.py with PostgreSQL connection to reminders table
- [ ] T119 [US4] Add periodic check for pending reminders (remind_at <= now AND sent = false) in notification-service/main.py
- [ ] T120 [US4] Implement send notification and mark reminder as sent (sent=true, sent_at=now) in notification-service/notifier.py
- [ ] T121 [US4] Add health check endpoint (/health) in notification-service/main.py
- [ ] T122 [US4] Create notification-service/Dockerfile with multi-stage Python build
- [ ] T123 [US4] Create notification-service/README.md with service documentation
- [ ] T124 [US4] Create k8s/notification-deployment.yaml with 2 replicas and Dapr annotations
- [ ] T125 [US4] Create k8s/notification-service.yaml (ClusterIP)
- [ ] T126 [US4] Add environment variables (DATABASE_URL, DAPR_HTTP_PORT) to notification-deployment.yaml

### Recurring Task Service (Microservice 2)

- [ ] T127 [P] [US4] Create recurring-service/ directory
- [ ] T128 [P] [US4] Create recurring-service/pyproject.toml with dependencies (fastapi, sqlmodel, dapr-sdk, python-dateutil, psycopg2-binary)
- [ ] T129 [P] [US4] Create recurring-service/main.py with FastAPI app
- [ ] T130 [US4] Add Dapr subscription endpoint for "task.completed" events in recurring-service/main.py
- [ ] T131 [US4] Create recurring-service/handlers.py with task completion event handler
- [ ] T132 [US4] Implement handler to check if completed task has recurring_enabled=true in recurring-service/handlers.py
- [ ] T133 [US4] Create recurring-service/date_calculator.py with calculate_next_due_date function
- [ ] T134 [US4] Implement daily pattern (+1 day) in date_calculator.py
- [ ] T135 [US4] Implement weekly pattern (+7 days) in date_calculator.py
- [ ] T136 [US4] Implement monthly pattern (+30 days) in date_calculator.py
- [ ] T137 [US4] Create recurring-service/task_creator.py with create_next_occurrence function
- [ ] T138 [US4] Implement task creation with copied properties (title, description, priority, tags, recurring_pattern) in task_creator.py
- [ ] T139 [US4] Set parent_task_id to original task ID in task_creator.py
- [ ] T140 [US4] Create recurring-service/database.py with PostgreSQL connection to tasks table
- [ ] T141 [US4] Add idempotency check using event_id to prevent duplicate task creation in recurring-service/handlers.py
- [ ] T142 [US4] Publish "task.created" event for new recurring task in recurring-service/task_creator.py
- [ ] T143 [US4] Add health check endpoint (/health) in recurring-service/main.py
- [ ] T144 [US4] Create recurring-service/Dockerfile with multi-stage Python build
- [ ] T145 [US4] Create recurring-service/README.md with service documentation
- [ ] T146 [US4] Create k8s/recurring-deployment.yaml with replicas: 1 (CRITICAL) and Dapr annotations
- [ ] T147 [US4] Create k8s/recurring-service.yaml (ClusterIP)
- [ ] T148 [US4] Add environment variables (DATABASE_URL, DAPR_HTTP_PORT) to recurring-deployment.yaml

### Audit Service (Microservice 3)

- [ ] T149 [P] [US4] Create audit-service/ directory
- [ ] T150 [P] [US4] Create audit-service/pyproject.toml with dependencies (fastapi, sqlmodel, dapr-sdk, psycopg2-binary)
- [ ] T151 [P] [US4] Create audit-service/main.py with FastAPI app
- [ ] T152 [US4] Add Dapr subscription endpoint for all task events (task.created, task.updated, task.completed, task.deleted) in audit-service/main.py
- [ ] T153 [US4] Create audit-service/handlers.py with generic event handler
- [ ] T154 [US4] Create audit-service/logger.py with log_event function
- [ ] T155 [US4] Implement audit log insertion (event_id, event_type, user_id, task_id, event_data, timestamp) in audit-service/logger.py
- [ ] T156 [US4] Store complete event JSON in event_data JSONB column in audit-service/logger.py
- [ ] T157 [US4] Create audit-service/database.py with PostgreSQL connection to audit_log table
- [ ] T158 [US4] Add idempotency check using event_id UNIQUE constraint in audit-service/logger.py
- [ ] T159 [US4] Add health check endpoint (/health) in audit-service/main.py
- [ ] T160 [US4] Create audit-service/Dockerfile with multi-stage Python build
- [ ] T161 [US4] Create audit-service/README.md with service documentation
- [ ] T162 [US4] Create k8s/audit-deployment.yaml with 2 replicas and Dapr annotations
- [ ] T163 [US4] Create k8s/audit-service.yaml (ClusterIP)
- [ ] T164 [US4] Add environment variables (DATABASE_URL, DAPR_HTTP_PORT) to audit-deployment.yaml

### Local Kubernetes Deployment (Part B Testing)

- [ ] T165 [US4] Install Dapr CLI on local machine (dapr init --kubernetes)
- [ ] T166 [US4] Deploy Dapr to Minikube/Docker Desktop Kubernetes cluster
- [ ] T167 [US4] Apply k8s/namespace.yaml to create todo-app namespace
- [ ] T168 [US4] Apply k8s/dapr-config.yaml to namespace
- [ ] T169 [US4] Apply all Dapr components in k8s/dapr-components/ directory
- [ ] T170 [US4] Apply k8s/redpanda-deployment.yaml and k8s/redpanda-service.yaml
- [ ] T171 [US4] Wait for Redpanda pod to be ready (kubectl wait)
- [ ] T172 [US4] Apply k8s/configmap.yaml and k8s/secrets.yaml with updated values
- [ ] T173 [US4] Build backend Docker image with updated code
- [ ] T174 [US4] Build notification-service Docker image
- [ ] T175 [US4] Build recurring-service Docker image
- [ ] T176 [US4] Build audit-service Docker image
- [ ] T177 [US4] Apply k8s/backend-deployment.yaml with Dapr annotations
- [ ] T178 [US4] Apply k8s/notification-deployment.yaml
- [ ] T179 [US4] Apply k8s/recurring-deployment.yaml (verify replicas: 1)
- [ ] T180 [US4] Apply k8s/audit-deployment.yaml
- [ ] T181 [US4] Verify all pods are running (backend, notification, recurring, audit, dapr sidecars)
- [ ] T182 [US4] Check Dapr sidecar logs for successful Kafka connection

### End-to-End Validation for US4

- [ ] T183 [US4] Test: Create task via frontend/CLI and verify task.created event published to Kafka
- [ ] T184 [US4] Test: Verify audit-service logged task.created event in audit_log table
- [ ] T185 [US4] Test: Update task and verify task.updated event published and logged
- [ ] T186 [US4] Test: Create recurring weekly task and mark complete
- [ ] T187 [US4] Test: Verify recurring-service consumed task.completed event
- [ ] T188 [US4] Test: Verify next task occurrence created with due_date +7 days
- [ ] T189 [US4] Test: Verify new task has parent_task_id referencing original task
- [ ] T190 [US4] Test: Set reminder on task for 2 hours before due date
- [ ] T191 [US4] Test: Wait for reminder time to arrive (or manually update remind_at for faster test)
- [ ] T192 [US4] Test: Verify notification-service sent reminder (check logs and reminders.sent=true)
- [ ] T193 [US4] Test: Query audit_log table and verify complete event history for all task operations
- [ ] T194 [US4] Test: Verify event ordering (events processed in order for same user_id)
- [ ] T195 [US4] Test: Verify idempotency (reprocess same event_id, no duplicate audit logs or recurring tasks)

**Checkpoint Part B**: Event-driven architecture complete - all microservices working, events flowing, audit trail complete, recurring tasks auto-creating, reminders delivering

---

## Phase 7: User Story 5 - Cloud-Scale Production Deployment (Priority: P4)

**Goal**: Deploy to cloud Kubernetes with CI/CD, public URL, and auto-scaling

**Independent Test**: Access public URL, verify all features work, test auto-scaling

### Cloud Infrastructure Setup (Part C)

- [ ] T196 [US5] Choose cloud provider (DigitalOcean DOKS, Google GKE, or Azure AKS)
- [ ] T197 [US5] Create cloud Kubernetes cluster (minimum 3 nodes, 2 vCPU each)
- [ ] T198 [US5] Configure kubectl context to access cloud cluster
- [ ] T199 [US5] Sign up for Redpanda Cloud free tier
- [ ] T200 [US5] Create Redpanda Cloud cluster and note bootstrap servers
- [ ] T201 [US5] Create Kafka topics (task-events, reminders, task-updates) in Redpanda Cloud console
- [ ] T202 [US5] Generate Redpanda Cloud API credentials (SASL username/password)
- [ ] T203 [US5] Update k8s/dapr-components/kafka-pubsub.yaml with Redpanda Cloud brokers and SASL auth
- [ ] T204 [US5] Remove k8s/redpanda-deployment.yaml from cloud deployment (not needed with managed service)

### Container Registry Setup

- [ ] T205 [US5] Choose container registry (Docker Hub, GitHub Container Registry, or cloud provider registry)
- [ ] T206 [US5] Create repositories for backend, notification-service, recurring-service, audit-service images
- [ ] T207 [US5] Configure authentication secrets for container registry
- [ ] T208 [US5] Update Kubernetes manifests with registry image paths

### CI/CD Pipeline (GitHub Actions)

- [ ] T209 [US5] Create .github/workflows/deploy.yml with GitHub Actions workflow
- [ ] T210 [US5] Add workflow trigger on push to main branch in deploy.yml
- [ ] T211 [US5] Add build job for backend service (Docker build and push) in deploy.yml
- [ ] T212 [US5] Add build job for notification-service (Docker build and push) in deploy.yml
- [ ] T213 [US5] Add build job for recurring-service (Docker build and push) in deploy.yml
- [ ] T214 [US5] Add build job for audit-service (Docker build and push) in deploy.yml
- [ ] T215 [US5] Add build job for frontend service (Docker build and push) in deploy.yml
- [ ] T216 [US5] Add deploy job with kubectl apply for all Kubernetes manifests in deploy.yml
- [ ] T217 [US5] Configure GitHub Actions secrets (KUBECONFIG, DATABASE_URL, REDPANDA_CREDENTIALS, REGISTRY_CREDENTIALS)
- [ ] T218 [US5] Add health check validation step after deployment in deploy.yml
- [ ] T219 [US5] Add rollback step on deployment failure in deploy.yml

### Cloud Deployment

- [ ] T220 [US5] Install Dapr on cloud Kubernetes cluster (dapr init --kubernetes)
- [ ] T221 [US5] Apply k8s/namespace.yaml to cloud cluster
- [ ] T222 [US5] Apply k8s/dapr-config.yaml to cloud cluster
- [ ] T223 [US5] Create Kubernetes secret for Neon DATABASE_URL in cloud cluster
- [ ] T224 [US5] Create Kubernetes secret for Redpanda Cloud credentials in cloud cluster
- [ ] T225 [US5] Apply all k8s/dapr-components/ manifests with Redpanda Cloud configuration
- [ ] T226 [US5] Apply k8s/configmap.yaml with cloud-specific configuration
- [ ] T227 [US5] Push code to main branch to trigger CI/CD pipeline
- [ ] T228 [US5] Monitor GitHub Actions workflow for successful build and deployment
- [ ] T229 [US5] Verify all pods are running in cloud cluster (kubectl get pods -n todo-app)
- [ ] T230 [US5] Verify Dapr sidecars are injected and healthy
- [ ] T231 [US5] Check pod logs for errors (backend, notification, recurring, audit services)
- [ ] T232 [US5] Update k8s/frontend-service.yaml type to LoadBalancer for public access
- [ ] T233 [US5] Apply frontend-service.yaml and wait for EXTERNAL-IP assignment
- [ ] T234 [US5] Access application via public LoadBalancer IP/URL
- [ ] T235 [US5] Verify frontend loads and connects to backend API

### Production Validation for US5

- [ ] T236 [US5] Test: Create task via public URL and verify task is created
- [ ] T237 [US5] Test: Verify all Phase V features work (priorities, tags, search, filter, sort)
- [ ] T238 [US5] Test: Create recurring task and complete it, verify next occurrence auto-created in cloud
- [ ] T239 [US5] Test: Set reminder and verify notification delivered in cloud
- [ ] T240 [US5] Test: Query audit_log table and verify events are logged in cloud
- [ ] T241 [US5] Test: Make code change, push to main, verify CI/CD deploys automatically within 15 minutes
- [ ] T242 [US5] Test: Simulate pod failure (kubectl delete pod), verify Kubernetes auto-restarts within 2 minutes
- [ ] T243 [US5] Test: Generate load (multiple concurrent task operations), verify services remain responsive
- [ ] T244 [US5] Test: Scale backend deployment to 5 replicas (kubectl scale), verify load balancing works
- [ ] T245 [US5] Test: Verify horizontal pod autoscaling triggers under load (if configured)
- [ ] T246 [US5] Test: Check resource utilization (kubectl top pods), verify within acceptable limits

**Checkpoint Part C**: Cloud deployment complete - application accessible via public URL, CI/CD working, auto-scaling functional

---

## Phase 8: Polish - Documentation and Final Testing

**Purpose**: Complete documentation, final validation, and deployment verification

### Documentation

- [ ] T247 [P] Create docs/ARCHITECTURE.md with system design overview
- [ ] T248 [P] Add event flow diagrams to docs/ARCHITECTURE.md (task.created → audit, task.completed → recurring, reminder.scheduled → notification)
- [ ] T249 [P] Document event schemas with JSON examples in docs/ARCHITECTURE.md
- [ ] T250 [P] Add service responsibilities and scaling guidelines to docs/ARCHITECTURE.md
- [ ] T251 [P] Create docs/QUICKSTART.md with Part A, B, C setup guides
- [ ] T252 [P] Add Part A local development setup (database migrations, run backend) to docs/QUICKSTART.md
- [ ] T253 [P] Add Part B local Kubernetes setup (Minikube, Dapr, Redpanda) to docs/QUICKSTART.md
- [ ] T254 [P] Add Part C cloud deployment setup (cluster creation, Redpanda Cloud, CI/CD) to docs/QUICKSTART.md
- [ ] T255 [P] Update README.md with Phase V overview and quick start links
- [ ] T256 [P] Add troubleshooting section to README.md (common issues, kubectl commands, log access)
- [ ] T257 [P] Document all MCP tools with parameters and examples in README.md
- [ ] T258 [P] Add environment variable reference to README.md

### Final Testing and Validation

- [ ] T259 Test all 5 user story acceptance scenarios independently
- [ ] T260 Verify FR-001 through FR-010 (Advanced Task Management requirements)
- [ ] T261 Verify FR-011 through FR-017 (Recurring Tasks requirements)
- [ ] T262 Verify FR-018 through FR-025 (Due Dates and Reminders requirements)
- [ ] T263 Verify FR-026 through FR-039 (Event-Driven Architecture requirements)
- [ ] T264 Verify FR-040 through FR-045 (Data Persistence requirements)
- [ ] T265 Verify FR-046 through FR-052 (Cloud Deployment requirements)
- [ ] T266 Verify all Success Criteria SC-001 through SC-020
- [ ] T267 Test all edge cases documented in spec.md
- [ ] T268 Verify database indexes improve query performance (check EXPLAIN ANALYZE)
- [ ] T269 Verify event processing latency is under 2 seconds
- [ ] T270 Verify system handles 10,000 tasks per user without degradation
- [ ] T271 Verify complete audit trail for 100% of task operations
- [ ] T272 Run quickstart.md validation for all three parts

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - start immediately
- **Foundational (Phase 2)**: Depends on Setup - BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Foundational - can start after Phase 2
- **US2 (Phase 4)**: Depends on Foundational and US1 (priority/tags/due_date fields) - can start after Phase 3
- **US3 (Phase 5)**: Depends on Foundational and US1 (due_date field) - can start after Phase 3
- **US4 (Phase 6)**: Depends on US1, US2, US3 complete - requires all features implemented for event-driven architecture
- **US5 (Phase 7)**: Depends on US4 complete - requires local event-driven system working before cloud deployment
- **Polish (Phase 8)**: Depends on all desired user stories complete

### Three-Part Strategy Dependencies

- **Part A** (US1, US2, US3): Sequential within part (US1 → US2/US3 can be parallel)
- **Part B** (US4): Requires Part A complete; validates event-driven architecture locally
- **Part C** (US5): Requires Part B complete; validates cloud deployment

### User Story Dependencies

- **US1 (P1)**: Foundation - no dependencies on other stories
- **US2 (P2)**: Requires US1 (uses priority, tags, due_date fields from US1)
- **US3 (P2)**: Requires US1 (uses due_date field from US1); can be parallel with US2
- **US4 (P3)**: Requires US1, US2, US3 complete (event-driven wraps all features)
- **US5 (P4)**: Requires US4 complete (deploys complete event-driven system)

### Within Each User Story

- Models before tools
- Tools before agent training
- Implementation before validation
- Story complete before moving to next

### Parallel Opportunities

- **Setup**: T002, T003 can run in parallel
- **Foundational Models**: T025, T026 can run in parallel (different files)
- **US4 Service Setup**: T110-T111, T127-T128, T149-T150 can run in parallel (different services)
- **US4 Docker Builds**: T173-T176 can run in parallel (different images)
- **Documentation**: T247-T258 can all run in parallel (different files)

---

## Implementation Strategy

### Sequential Three-Part Approach (MANDATORY)

1. **Part A - Advanced Features** (Phases 1-5: Setup → Foundational → US1 → US2 → US3)
   - Complete all tasks T001-T088
   - Validate each user story independently
   - **Go/No-Go Gate**: All FR-001 through FR-025 validated locally
   - Duration: 8-10 hours

2. **Part B - Event-Driven Architecture** (Phase 6: US4)
   - Complete all tasks T089-T195
   - Deploy to local Kubernetes with Redpanda
   - Validate end-to-end event flow
   - **Go/No-Go Gate**: All FR-026 through FR-045 validated on Minikube
   - Duration: 10-12 hours

3. **Part C - Cloud Deployment** (Phase 7: US5)
   - Complete all tasks T196-T246
   - Deploy to cloud with CI/CD
   - Validate public accessibility and scaling
   - **Go/No-Go Gate**: All FR-046 through FR-052 validated in cloud
   - Duration: 8-10 hours

4. **Part D - Polish** (Phase 8)
   - Complete all tasks T247-T272
   - Final documentation and validation
   - Duration: 2-3 hours

**Total Estimated Duration**: 28-35 hours

### MVP Validation Points

- After US1 (T062): Basic advanced features working
- After US3 (T088): Part A complete - all features configured
- After US4 (T195): Part B complete - event-driven system working locally
- After US5 (T246): Part C complete - production deployment live
- After Polish (T272): Phase V complete and documented

---

## Notes

- **[P]** tasks can run in parallel (different files, no dependencies)
- **[Story]** labels map tasks to user stories for traceability
- Tests are OPTIONAL - focus on manual validation via acceptance scenarios
- Each user story should be independently testable
- Stop at any checkpoint to validate progress
- Part A → Part B → Part C sequence is MANDATORY (no skipping)
- Recurring-service MUST have replicas: 1 (single instance to prevent duplicates)
- All events must include event_id for idempotency
- Kafka partitioning by user_id ensures event ordering per user
- Dapr abstracts infrastructure (Redpanda, Redis, secrets) from application code
