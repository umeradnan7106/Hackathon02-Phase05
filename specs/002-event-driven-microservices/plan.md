# Implementation Plan: Event-Driven Microservices Architecture (Phase V)

**Branch**: `002-event-driven-microservices` | **Date**: 2026-02-05 | **Spec**: [spec.md](./spec.md)

## Summary

Phase V transforms the Phase IV Kubernetes-based todo application into a production-grade event-driven microservices system with advanced task management features (priorities, tags, search, filtering, recurring tasks, reminders). The implementation follows a three-part sequential strategy: **Part A** adds advanced features to the existing application, **Part B** implements event-driven architecture with Kafka/Redpanda and three new microservices (Notification, Recurring Task, Audit) running locally on Minikube, and **Part C** deploys the complete system to cloud Kubernetes (DigitalOcean/GCP/Azure) with CI/CD pipeline.

**Technical Approach**: Extend existing FastAPI backend with new database columns and enhanced MCP tools; publish events via Dapr Pub/Sub abstraction to Kafka topics; implement three independent microservices as event consumers; deploy with Dapr sidecars for infrastructure abstraction; validate each part independently before proceeding.

---

## Technical Context

**Language/Version**: Python 3.13 (backend/microservices), TypeScript/Next.js (frontend - unchanged)

**Primary Dependencies**:
- **Backend Extensions**: kafka-python or aiokafka (Kafka client), dapr-sdk (Dapr integration), python-dateutil (recurring date calculations)
- **Event Streaming**: Redpanda (Kafka-compatible) - Docker container locally, Redpanda Cloud for production
- **Dapr Runtime**: v1.14+ (distributed application runtime with sidecar pattern)
- **Existing Stack**: FastAPI, SQLModel, Neon PostgreSQL, OpenAI/Gemini agents, MCP protocol

**Storage**:
- **PostgreSQL (Neon)** - Extended schema with new columns (priority, tags, due_date, recurring_pattern, recurring_enabled, parent_task_id) and new tables (reminders, audit_log)
- **Database Migration Strategy**: Alembic or raw SQL ALTER TABLE statements applied before Part A deployment
- **Event Store**: Kafka topics with 7-day retention (task-events, reminders, task-updates)

**Testing**:
- **Part A**: pytest for MCP tool extensions, database operations, AI agent command understanding
- **Part B**: Integration tests for event publishing/consuming, end-to-end event flow validation, idempotency tests
- **Part C**: Production smoke tests, health check validation, scaling tests

**Target Platform**:
- **Part A**: Local development (existing FastAPI + PostgreSQL)
- **Part B**: Minikube/Docker Desktop Kubernetes with local Redpanda
- **Part C**: Cloud Kubernetes (DigitalOcean DOKS / Google GKE / Azure AKS)

**Project Type**: Web application with microservices architecture (frontend + backend + 3 microservices)

**Performance Goals**:
- Task operations: <200ms p95 latency (including event publishing)
- Event processing: <2 seconds from publish to consumer processing
- Database queries: <100ms with proper indexing on priority, tags, due_date
- Reminder checks: Every 5 minutes (cron trigger)
- Support 10,000 tasks per user without performance degradation

**Constraints**:
- **Single Replica Constraint**: Recurring task service MUST run exactly 1 replica to prevent duplicate task creation
- **Event Ordering**: Events for the same task MUST be processed in order (Kafka partitioning by user_id)
- **Idempotency**: All event handlers MUST be idempotent (use event_id for deduplication)
- **Backward Compatibility**: All Phase IV features MUST continue working after Part A (no breaking changes)
- **Sequential Implementation**: Part A → B → C; no skipping or parallelization

**Scale/Scope**:
- **Users**: Existing Phase IV user base (multi-user JWT authentication)
- **Tasks per User**: 10,000+ with optimized queries
- **Event Throughput**: Redpanda Cloud free tier (10GB storage, 10MB/s) sufficient for MVP
- **Microservices**: 3 new services (Notification: 2 replicas, Recurring: 1 replica, Audit: 2 replicas)
- **Kubernetes Pods**: ~15-20 total (frontend: 2, backend: 3, microservices: 5, Dapr sidecars: matching)

---

## Constitution Check

**GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.**

### Alignment with Constitution Principles

**Event-Driven Architecture (MANDATORY)** ✅
- All task state changes publish events to Kafka topics
- Services communicate exclusively via events (no direct service-to-service calls)
- Backend acts as event producer, microservices as event consumers
- **Compliance**: Full adherence; architecture designed around event-driven principles

**Loose Coupling (MANDATORY)** ✅
- Services are independent with no direct dependencies
- Microservices only depend on event schemas, not other services
- Service failures isolated (e.g., notification service down doesn't affect task creation)
- **Compliance**: Full adherence; Kafka provides asynchronous decoupling

**Microservices (MANDATORY)** ✅
- Each service has single responsibility (Notification: reminders, Recurring: auto-creation, Audit: logging)
- Services independently deployable and scalable (except recurring: 1 replica constraint)
- Services share no database connections or state
- **Compliance**: Full adherence; three new purpose-built microservices

**Async Processing (MANDATORY)** ✅
- Event publishing is non-blocking (fire-and-forget with acknowledgment)
- Event handlers process asynchronously in background
- Long-running operations (reminder checks) use Dapr cron binding
- **Compliance**: Full adherence; all operations use async patterns

**Dapr Abstraction (MANDATORY)** ✅
- Services use Dapr Pub/Sub API instead of Kafka client libraries
- Infrastructure abstracted via Dapr components (kafka-pubsub, statestore, secrets)
- Code remains infrastructure-agnostic (can switch from Redpanda to MSK without code changes)
- **Compliance**: Full adherence; Dapr HTTP API for all infrastructure operations

**Spec-Driven Development (MANDATORY)** ✅
- Detailed specification created before implementation (spec.md)
- All requirements, acceptance criteria, and success metrics documented
- This plan created before any code changes
- **Compliance**: Full adherence; spec.md contains 52 functional requirements with acceptance scenarios

**Incremental Approach (MANDATORY)** ✅
- Three-part sequential strategy: Features → Local Deployment → Cloud Deployment
- Each part has explicit go/no-go criteria before proceeding
- No skipping or parallel implementation
- **Compliance**: Full adherence; Part A→B→C enforced by design

**Quality Standards (MANDATORY)** ✅
- Event schemas documented with JSON examples
- Message ordering guaranteed via Kafka partitioning
- Consumer groups properly configured per service
- Idempotency enforced with event_id tracking
- **Compliance**: Full adherence; quality gates defined for each part

### Potential Violations & Justifications

**None identified.** All constitutional principles are respected by the Phase V architecture.

---

## Project Structure

### Documentation (Phase V - Feature 002)

```text
specs/002-event-driven-microservices/
├── spec.md              # Feature specification (user stories, requirements, success criteria)
├── plan.md              # This file (implementation plan with research and design)
├── tasks.md             # Detailed task breakdown (created separately via /sp.tasks)
└── checklists/
    └── requirements.md  # Specification quality checklist
```

### Source Code (Repository Root)

```text
phase05/
├── backend/                      # Enhanced FastAPI backend (Phase IV + V)
│   ├── models.py                 # Extended Task, new Reminder, AuditLog models
│   ├── mcp_server.py             # Enhanced MCP tools (add_task, list_tasks, etc.)
│   ├── agent.py                  # Enhanced AI agent (Gemini with new instructions)
│   ├── kafka_publisher.py        # NEW: Dapr Pub/Sub event publishing
│   ├── main.py                   # FastAPI app (unchanged)
│   ├── database.py               # Database connection (unchanged)
│   ├── auth.py                   # JWT authentication (unchanged)
│   ├── routes/                   # API routes (unchanged)
│   ├── migrations/               # NEW: Database migration SQL files
│   │   ├── 001_add_advanced_features.sql
│   │   └── 002_create_reminder_audit_tables.sql
│   ├── pyproject.toml            # Dependencies (add aiokafka, dapr-sdk, python-dateutil)
│   ├── Dockerfile                # Multi-stage build (unchanged)
│   └── tests/                    # Unit tests (extend for new features)
│
├── notification-service/         # NEW: Reminder notification microservice
│   ├── main.py                   # FastAPI app with Dapr subscription
│   ├── handlers.py               # Event handlers (reminder.scheduled)
│   ├── notifier.py               # Notification logic (console log for MVP)
│   ├── database.py               # Database connection (reminders table)
│   ├── pyproject.toml            # Dependencies (fastapi, sqlmodel, dapr-sdk)
│   ├── Dockerfile                # Multi-stage build
│   ├── tests/                    # Unit tests
│   └── README.md                 # Service documentation
│
├── recurring-service/            # NEW: Recurring task automation microservice
│   ├── main.py                   # FastAPI app with Dapr subscription
│   ├── handlers.py               # Event handlers (task.completed)
│   ├── task_creator.py           # Logic to create next task occurrence
│   ├── date_calculator.py        # Calculate next due date (daily/weekly/monthly)
│   ├── database.py               # Database connection (tasks table)
│   ├── pyproject.toml            # Dependencies (fastapi, sqlmodel, dapr-sdk, python-dateutil)
│   ├── Dockerfile                # Multi-stage build
│   ├── tests/                    # Unit tests
│   └── README.md                 # Service documentation
│
├── audit-service/                # NEW: Event logging microservice
│   ├── main.py                   # FastAPI app with Dapr subscription
│   ├── handlers.py               # Event handlers (all task events)
│   ├── logger.py                 # Logic to write to audit_log table
│   ├── database.py               # Database connection (audit_log table)
│   ├── pyproject.toml            # Dependencies (fastapi, sqlmodel, dapr-sdk)
│   ├── Dockerfile                # Multi-stage build
│   ├── tests/                    # Unit tests
│   └── README.md                 # Service documentation
│
├── frontend/                     # Next.js frontend (Phase IV, minimal changes)
│   ├── src/                      # Existing structure (unchanged)
│   ├── package.json              # Dependencies (unchanged)
│   ├── Dockerfile                # Existing Dockerfile
│   └── README.md                 # Existing README
│
├── k8s/                          # Kubernetes manifests
│   ├── namespace.yaml            # todo-app namespace
│   ├── configmap.yaml            # Shared config (updated with Kafka brokers)
│   ├── secrets.yaml.template     # Template for secrets (not committed)
│   ├── dapr-config.yaml          # NEW: Global Dapr configuration
│   ├── dapr-components/          # NEW: Dapr component definitions
│   │   ├── kafka-pubsub.yaml
│   │   ├── statestore.yaml
│   │   ├── cron-binding.yaml
│   │   └── secrets.yaml
│   ├── backend-deployment.yaml   # Updated with Dapr annotations
│   ├── backend-service.yaml      # Unchanged
│   ├── notification-deployment.yaml  # NEW
│   ├── notification-service.yaml     # NEW
│   ├── recurring-deployment.yaml     # NEW (replicas: 1)
│   ├── recurring-service.yaml        # NEW
│   ├── audit-deployment.yaml         # NEW
│   ├── audit-service.yaml            # NEW
│   ├── frontend-deployment.yaml      # Unchanged
│   ├── frontend-service.yaml         # Unchanged (LoadBalancer)
│   └── redpanda-deployment.yaml      # NEW (local only)
│
├── .github/workflows/            # CI/CD pipeline
│   └── deploy.yml                # NEW: GitHub Actions workflow
│
├── docs/                         # Documentation
│   ├── ARCHITECTURE.md           # NEW: System design, event flows, diagrams
│   └── QUICKSTART.md             # NEW: Part A, B, C setup guides
│
├── .specify/                     # Specify templates (existing)
│   └── memory/
│       └── constitution.md       # Phase V constitution
│
└── README.md                     # Updated with Phase V setup instructions
```

**Structure Decision**:
- **Web application structure** with microservices extension
- **Rationale**: Backend + frontend from Phase IV remain; three new microservices added as independent directories
- **Service Independence**: Each microservice has own Dockerfile, dependencies, tests, README
- **Shared Resources**: All services use same database (Neon PostgreSQL) and event bus (Kafka via Dapr)

---

## Complexity Tracking

**No violations of constitution principles detected.** Phase V architecture respects all mandatory principles:
- Event-driven, loose coupling, microservices, async processing, Dapr abstraction ✅
- Spec-driven, incremental, quality standards ✅
- No unnecessary complexity introduced; each component justified by requirements ✅

---

## Next Steps

**Planning Complete** ✅ - Proceed to `/sp.tasks` to generate detailed task breakdown.

This plan provides:
- Complete technical context and constraints
- Constitution compliance validation
- Comprehensive project structure for all 3 microservices
- Clear three-part implementation strategy
- Ready for task generation and implementation
