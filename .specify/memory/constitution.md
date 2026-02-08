<!--
SYNC IMPACT REPORT
==================
Version Change: 3.0.0 → 4.0.0
Rationale: MAJOR version bump - Phase V represents a backward-incompatible architectural shift from containerized microservices to event-driven microservices with message streaming (Kafka/Redpanda), asynchronous communication patterns, and distributed runtime (Dapr). This introduces fundamentally different service communication paradigms, event sourcing patterns, and cloud deployment requirements compared to Phase IV's direct service communication.

Modified Principles:
- Development Philosophy: Added Event-Driven First, Dapr Abstraction, Cloud Deployment, Incremental Implementation (Part A→B→C)
- Architecture Philosophy: Added Event-Driven, Loose Coupling, Async Processing principles
- Quality Standards: Added Event Schema Validation, Message Ordering, Consumer Group Management, Idempotency
- Technology Stack: Added Kafka/Redpanda, Dapr runtime, three new microservices (Notification, Recurring Task, Audit)
- System Architecture: Transformed from synchronous request-response to event-driven pub/sub architecture
- Deployment: Extended from local Kubernetes to cloud Kubernetes (DOKS/GKE/AKS) with managed Kafka

Added Sections:
1. Foundation Context (2.2) - Three-Part Implementation (Part A: Features, Part B: Local, Part C: Cloud)
2. Event-Driven Architecture (6) - Kafka topics, event schemas, message patterns
3. Microservices Specification (7) - Three new services (Notification, Recurring Task, Audit)
4. Dapr Integration (8) - Building blocks, components, abstraction benefits
5. Database Schema Extensions (9) - New columns (priority, tags, due_date, recurring), new tables (reminders, audit_log)
6. Advanced Features Specification (10) - Priorities, tags, search/filter/sort, recurring tasks, due dates, reminders
7. Cloud Deployment Options (11) - DigitalOcean, Google Cloud, Azure comparison
8. CI/CD Pipeline (12) - GitHub Actions workflow for cloud deployment
9. Kafka Topics (6.1) - task-events, reminders, task-updates with retention policies
10. Event Schemas (6.2) - Task Event and Reminder Event JSON structures
11. Dapr Components (8.3) - kafka-pubsub, statestore, secrets, cron binding configurations

Removed Sections:
- None (Phase IV sections preserved as foundation)

Modified Sections:
- Project Identity: Updated from Phase IV to Phase V, Event-Driven Microservices Architecture
- Core Principles: Added event-driven, async, loose coupling, Dapr abstraction principles
- Technology Stack: Added Kafka, Redpanda, Dapr, three microservices
- System Architecture: Extended with event streaming layer and pub/sub communication
- Quality Gates: Updated with three parts (Features, Local Deployment, Cloud Deployment)
- Database: Extended schema with new columns and tables
- Deliverables: Added notification-service, recurring-service, audit-service, dapr-components, CI/CD pipeline
- Success Criteria: Extended with event-driven, microservices, and cloud deployment requirements

Templates Requiring Updates:
✅ plan-template.md - Will reference event-driven architecture, Kafka integration, Dapr components, microservices design
✅ spec-template.md - Will include event schemas, pub/sub patterns, Dapr building blocks, cloud deployment specs
✅ tasks-template.md - Will include database migrations, Kafka setup, microservice creation, Dapr configuration, cloud deployment tasks

Follow-up TODOs:
- None - All placeholders filled with concrete Phase V values
- Constitution ready for Event-Driven Microservices implementation
-->

# Advanced Cloud-Native Todo Chatbot Constitution
## Phase V - Event-Driven Microservices Architecture

## 1. Project Identity

**Project Name:** Advanced Todo Chatbot (Event-Driven)
**Hackathon:** Panaversity Hackathon II - Phase V
**Phase:** Advanced Cloud Deployment with Event-Driven Architecture
**Purpose:** Transform Phase IV application into production-grade event-driven microservices system with advanced features, Kafka messaging, Dapr integration, and cloud deployment.

**What We're Building:**
Enterprise-level todo application with:
- Advanced features (recurring tasks, reminders, priorities, tags)
- Event-driven architecture (Kafka/Redpanda)
- Microservices (3 new services)
- Dapr runtime (sidecar pattern)
- Cloud deployment (DigitalOcean/GCP/Azure)
- CI/CD pipeline (GitHub Actions)

---

## 2. Foundation Context

### 2.1 Building on Phase IV
Phase V builds on Phase IV Kubernetes deployment:
- ✅ Dockerized application (frontend, backend)
- ✅ Kubernetes manifests
- ✅ AI chatbot with MCP tools
- ✅ OpenAI Agents SDK
- ✅ Local K8s deployment (Docker Desktop/Minikube)
- ✅ Neon PostgreSQL database

**What we're adding:** Production-grade features and architecture

### 2.2 Three-Part Implementation

**Part A: Advanced Features**
```
Intermediate Level:
├─> Priorities (high, medium, low)
├─> Tags (#work, #personal, #urgent)
├─> Search (find tasks by keyword)
├─> Filter (by priority, tag, status)
└─> Sort (by date, priority, title)

Advanced Level:
├─> Recurring Tasks (daily, weekly, monthly)
├─> Due Dates (task deadlines)
└─> Reminders (notifications before due)
```

**Part B: Local Deployment (Minikube)**
```
├─> Kafka (Redpanda container)
├─> Event-driven architecture
├─> 3 new microservices
├─> Dapr integration
└─> Full local testing
```

**Part C: Cloud Deployment**
```
├─> DigitalOcean/GCP/Azure Kubernetes
├─> Redpanda Cloud (managed Kafka)
├─> Production Dapr setup
├─> CI/CD pipeline
├─> Monitoring & logging
└─> Public deployment
```

---

## 3. Core Principles

### 3.1 Architecture Philosophy

**Event-Driven (MANDATORY)**

Services MUST communicate via events, not direct calls. All state changes MUST be published as events to Kafka topics. Services MUST be event producers and/or consumers.

**Rationale:** Event-driven architecture enables loose coupling, asynchronous processing, event sourcing, audit trails, and independent service scaling.

**Loose Coupling (MANDATORY)**

Services MUST be independent with no direct dependencies. Services MUST scale separately. Service failures MUST NOT cascade to other services.

**Rationale:** Loose coupling enables independent deployment, scaling, and failure isolation. Services can evolve independently without coordinated releases.

**Microservices (MANDATORY)**

Each service MUST have single responsibility. Services MUST communicate only via events. Services MUST be independently deployable.

**Rationale:** Microservices enable team autonomy, technology diversity, independent scaling, and fault isolation.

**Async Processing (MANDATORY)**

Operations MUST be non-blocking. Services MUST process events asynchronously. Long-running operations MUST use background processing.

**Rationale:** Asynchronous processing improves responsiveness, enables horizontal scaling, and prevents cascading failures.

**Dapr Abstraction (MANDATORY)**

Services MUST use Dapr building blocks for infrastructure. Services MUST NOT directly depend on Kafka client libraries. Infrastructure concerns MUST be abstracted via Dapr APIs.

**Rationale:** Dapr provides portable abstractions, simplifies code, enables infrastructure changes without code changes, and provides built-in resilience patterns.

### 3.2 Development Philosophy

**Spec-Driven Development (MANDATORY)**

All features MUST be specified in detail before any code is written. Specifications define requirements, architecture, acceptance criteria, and success metrics before implementation begins.

**Rationale:** Clear specifications prevent scope creep, ensure alignment with objectives, and provide testable acceptance criteria.

**Incremental Approach (MANDATORY)**

Implementation MUST follow Part A → Part B → Part C sequence. Each part MUST be complete and tested before proceeding to next. No skipping or parallel parts.

**Rationale:** Incremental approach validates each layer (features, local deployment, cloud deployment) before adding complexity.

**Testing (MANDATORY)**

Local testing MUST be complete before cloud deployment. All features MUST work on Minikube before deploying to cloud. Cloud deployment is validation, not debugging.

**Rationale:** Local testing is faster, cheaper, and more controllable than cloud debugging.

**AI-Assisted (MANDATORY)**

Claude Code MUST be used for all development. All specifications, code, and documentation generated via AI assistance. No manual coding without AI validation.

**Rationale:** AI-assisted development ensures best practices, accelerates learning, and maintains consistency.

**Production-Ready (MANDATORY)**

All code MUST meet production standards. No prototypes or shortcuts. System MUST be deployable to real users.

**Rationale:** Production-ready code demonstrates mastery and creates portfolio-worthy projects.

**Quality Over Speed (MANDATORY)**

Code MUST be clean, maintainable, secure, and production-ready. Shortcuts that compromise quality are prohibited.

**Rationale:** Professional-grade infrastructure demonstrates mastery of cloud-native practices and creates a portfolio-worthy project.

**Documentation First (MANDATORY)**

All features, configurations, and architectural decisions MUST be documented as they are built. Documentation is not optional or deferred.

**Rationale:** Comprehensive documentation ensures the project can be understood, maintained, and extended by others.

### 3.3 Quality Standards

**Event Schema Validation (MANDATORY)**

All event schemas MUST be documented with JSON examples. Events MUST include event_id, event_type, timestamp, user_id. Schema violations MUST be rejected.

**Rationale:** Schema validation prevents data corruption, enables versioning, and provides contracts between services.

**Message Ordering (MANDATORY)**

Events MUST be processed in order per partition. Task events for same task MUST go to same partition. Ordering MUST be guaranteed within partition.

**Rationale:** Message ordering ensures consistency, prevents race conditions, and maintains data integrity.

**Consumer Group Management (MANDATORY)**

Each service MUST use appropriate consumer group. Services needing all events MUST use unique group. Services sharing load MUST use same group.

**Rationale:** Consumer groups enable load balancing, fault tolerance, and message replay capabilities.

**Idempotency (MANDATORY)**

Event handlers MUST be idempotent. Processing same event twice MUST produce same result. Use event_id for deduplication.

**Rationale:** Idempotency ensures exactly-once semantics, prevents duplicate processing, and enables retries.

**Clean Code (MANDATORY)**

All code (microservices, Dapr components, configs) MUST be:
- Readable with clear naming
- Well-organized following conventions
- Properly commented where logic is non-obvious
- Formatted consistently

**Security First (MANDATORY)**

Security MUST be built in from the start:
- Secrets stored in Kubernetes Secrets
- Kafka credentials managed via Dapr
- ConfigMaps for non-sensitive configuration only
- No secrets in container images or Git

**Rationale:** Security vulnerabilities in distributed systems can lead to cluster compromise and data breaches.

**Error Handling (MANDATORY)**

All errors MUST be handled gracefully:
- Event processing failures logged and retried
- Dead letter queues for unprocessable events
- Circuit breakers for external dependencies
- User-facing errors remain conversational

**Rationale:** Graceful error handling enables resilience and maintains user experience during failures.

**Professional Grade (MANDATORY)**

All deliverables MUST meet production-ready standards suitable for deployment to real users in production environments.

**Rationale:** This is not a prototype. The goal is to demonstrate production-ready event-driven microservices practices.

---

## 4. Technology Stack

### 4.1 New Technologies (Phase V)

**Kafka (Message Streaming) (MANDATORY)**

**Implementation:** Redpanda (Kafka-compatible)

**Local:** Redpanda Docker container
- Runs alongside Kubernetes on Minikube
- Single-node cluster
- Compatible with Kafka clients
- Minimal resource usage

**Cloud:** Redpanda Cloud Serverless (free tier)
- Fully managed service
- No infrastructure management
- Free tier: 10GB storage, 10MB/s throughput
- Production-grade reliability

**Purpose:** Event streaming, service communication, audit trails

**Rationale:** Kafka provides durable event streaming, message replay, and decoupled communication. Redpanda offers Kafka compatibility with simpler operations.

**Dapr (Distributed Runtime) (MANDATORY)**

**Version:** Latest stable (1.14+)

**Mode:** Sidecar pattern
- One Dapr sidecar per application container
- Communicates via HTTP/gRPC
- Injected automatically in Kubernetes

**Building Blocks Used:**
1. Pub/Sub - Kafka abstraction
2. State Management - Conversation state
3. Service Invocation - Inter-service calls
4. Bindings - Cron triggers
5. Secrets - Kubernetes secrets integration

**Purpose:** Infrastructure abstraction, portable code, built-in resilience

**Rationale:** Dapr simplifies distributed systems, enables infrastructure changes without code changes, and provides production-ready patterns.

**New Microservices (3) (MANDATORY)**

1. **Notification Service**
   - Purpose: Send reminders before task due dates
   - Technology: Python (FastAPI)
   - Events: Consumes from "reminders" topic
   - Scaling: Multiple replicas supported

2. **Recurring Task Service**
   - Purpose: Auto-create next occurrence of recurring tasks
   - Technology: Python (FastAPI)
   - Events: Consumes from "task-events" topic
   - Scaling: Single replica (avoid duplicates)

3. **Audit Service**
   - Purpose: Log all task operations for history/analytics
   - Technology: Python (FastAPI)
   - Events: Consumes ALL events from "task-events"
   - Scaling: Multiple replicas supported

**Rationale:** Microservices enable independent scaling, deployment, and failure isolation for specialized responsibilities.

### 4.2 Existing Stack (Continued)

**Frontend:** Next.js with ChatKit (unchanged from Phase IV)
**Backend:** FastAPI with OpenAI Agents + MCP (enhanced with Kafka publishing)
**Database:** Neon PostgreSQL (schema extended with new columns/tables)
**Orchestration:** Kubernetes (DOKS/GKE/AKS)
**CI/CD:** GitHub Actions

---

## 5. System Architecture

### 5.1 High-Level Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│                    KUBERNETES CLUSTER (DOKS/GKE/AKS)                   │
│                                                                         │
│  ┌───────────────────────────────────────────────────────────────────┐ │
│  │ Frontend Pods (2x)                                                │ │
│  │ - Next.js ChatKit UI                                              │ │
│  │ - User chat interface                                             │ │
│  └──────────────────────────┬────────────────────────────────────────┘ │
│                             ↓ REST API                                  │
│  ┌───────────────────────────────────────────────────────────────────┐ │
│  │ Backend Pods (3x) + Dapr Sidecar                                  │ │
│  │ - FastAPI + OpenAI Agents + MCP                                   │ │
│  │ - JWT validation                                                  │ │
│  │ - Publishes events to Kafka via Dapr                              │ │
│  └──────┬──────────────────────┬──────────────────────────────┬──────┘ │
│         │                      │                              │         │
│         ↓ Pub/Sub              ↓ DB Query                     ↓ Pub/Sub│
│  ┌──────────────────┐   ┌─────────────────┐   ┌─────────────────────┐ │
│  │ Notification     │   │   Neon DB       │   │ Recurring Task      │ │
│  │ Service + Dapr   │   │   (PostgreSQL)  │   │ Service + Dapr      │ │
│  │                  │   │                 │   │                     │ │
│  │ Consumes:        │   │   Tables:       │   │ Consumes:           │ │
│  │ - reminders      │   │   - tasks       │   │ - task-events       │ │
│  │                  │   │   - messages    │   │                     │ │
│  │ Sends:           │   │   - reminders   │   │ Publishes:          │ │
│  │ - notifications  │   │   - audit_log   │   │ - task.created      │ │
│  └──────────────────┘   └─────────────────┘   └─────────────────────┘ │
│         ↑                                                      ↑         │
│         │                                                      │         │
│         │                  ┌─────────────────────┐            │         │
│         │                  │ Audit Service       │            │         │
│         │                  │ + Dapr              │            │         │
│         │                  │                     │            │         │
│         │                  │ Consumes:           │            │         │
│         │                  │ - task-events       │            │         │
│         │                  │ (ALL events)        │            │         │
│         │                  │                     │            │         │
│         │                  │ Stores:             │            │         │
│         │                  │ - audit_log table   │            │         │
│         │                  └─────────────────────┘            │         │
│         │                            ↑                        │         │
│         └────────────────────────────┼────────────────────────┘         │
│                                      │                                   │
│                           ┌──────────┴──────────┐                       │
│                           │ Kafka/Redpanda      │                       │
│                           │ (via Dapr Pub/Sub)  │                       │
│                           │                     │                       │
│                           │ Topics:             │                       │
│                           │ - task-events       │                       │
│                           │ - reminders         │                       │
│                           │ - task-updates      │                       │
│                           └─────────────────────┘                       │
└─────────────────────────────────────────────────────────────────────────┘

External Services:
├─> Redpanda Cloud (Kafka as a Service)
├─> Neon (PostgreSQL as a Service)
└─> GitHub Actions (CI/CD)
```

**Request Flow (Task Creation with Reminder):**
1. User: "Add task 'Submit report' due Friday with reminder 1 day before"
2. Frontend sends to Backend API
3. Backend (MCP tool):
   - Creates task in Neon database
   - Creates reminder in reminders table
   - Publishes "task.created" event to Kafka via Dapr
   - Publishes "reminder.scheduled" event to Kafka via Dapr
4. Kafka distributes events to subscribers
5. Audit Service receives "task.created" → logs to audit_log table
6. Notification Service receives "reminder.scheduled" → schedules notification
7. On Thursday (1 day before due):
   - Notification Service (via Dapr cron binding) checks due reminders
   - Sends notification (console log for MVP)
   - Marks reminder as sent in database
8. User completes task on Friday
9. Backend publishes "task.completed" event
10. Recurring Task Service (if task is recurring):
    - Calculates next occurrence date
    - Creates new task instance
    - Publishes "task.created" event for next occurrence

---

## 6. Event-Driven Architecture

### 6.1 Kafka Topics

**Topic 1: task-events (MANDATORY)**

```
Purpose: All task CRUD operations
Producer: Backend (MCP tools)
Consumers: Recurring Task Service, Audit Service
Retention: 7 days
Partitions: 3 (partition by user_id for ordering)
Replication: 3 (production)

Event Types:
- task.created
- task.updated
- task.completed
- task.deleted
```

**Topic 2: reminders (MANDATORY)**

```
Purpose: Reminder notifications
Producer: Backend (when due date set)
Consumer: Notification Service
Retention: 1 day
Partitions: 3
Replication: 3 (production)

Event Type:
- reminder.scheduled
```

**Topic 3: task-updates (OPTIONAL - Future Enhancement)**

```
Purpose: Real-time client sync
Producer: Backend
Consumer: WebSocket Service (future)
Retention: 1 hour
Partitions: 3
Replication: 3

Event Type:
- task.changed
```

**Rationale:** Separate topics enable independent scaling, retention policies, and consumer group management per use case.

### 6.2 Event Schema

**Task Event (MANDATORY):**
```json
{
  "event_id": "uuid",
  "event_type": "task.created",
  "timestamp": "2026-02-05T10:00:00Z",
  "user_id": "user-abc",
  "task_id": 123,
  "task_data": {
    "id": 123,
    "title": "Team meeting",
    "description": "Weekly sync",
    "priority": "high",
    "tags": ["work", "recurring"],
    "due_date": "2026-02-12T10:00:00Z",
    "recurring_pattern": "weekly",
    "recurring_enabled": true,
    "is_complete": false
  }
}
```

**Reminder Event (MANDATORY):**
```json
{
  "event_id": "uuid",
  "event_type": "reminder.scheduled",
  "timestamp": "2026-02-05T10:00:00Z",
  "task_id": 123,
  "title": "Team meeting",
  "due_at": "2026-02-12T10:00:00Z",
  "remind_at": "2026-02-11T10:00:00Z",
  "user_id": "user-abc",
  "reminder_method": "notification"
}
```

**Rationale:** Standardized schemas enable schema evolution, validation, and inter-service contracts.

---

## 7. Microservices Specification

### 7.1 Notification Service (MANDATORY)

**Purpose:** Send reminders before task due dates

**Responsibilities:**
- Consume from "reminders" topic via Dapr
- Check if remind_at time reached (cron trigger every 5 minutes)
- Send notification (console log for MVP, extensible to email/push)
- Mark reminder as sent in database
- Handle failures and retries with exponential backoff

**Technology:**
- Language: Python 3.13
- Framework: FastAPI
- Dapr: Pub/Sub component (subscription), Cron binding (scheduler)
- Database: Neon PostgreSQL (reminders table)

**Scaling:** Can run multiple replicas (Kafka consumer groups distribute load)

**Deployment:**
```yaml
Replicas: 2
Resources:
  Requests: memory=128Mi, cpu=100m
  Limits: memory=256Mi, cpu=200m
Health Checks: /health endpoint
```

**Rationale:** Dedicated notification service enables independent scaling during high-reminder periods and extensibility to multiple notification channels.

---

### 7.2 Recurring Task Service (MANDATORY)

**Purpose:** Auto-create next occurrence of recurring tasks

**Responsibilities:**
- Consume from "task-events" topic via Dapr
- Filter for task.completed events
- Check if task is recurring (recurring_enabled=true)
- Calculate next occurrence date based on pattern
- Create new task instance in database
- Publish task.created event for next occurrence

**Recurring Patterns:**
```
daily: Next day same time
weekly: Next week same day/time
monthly: Next month same date/time
```

**Technology:**
- Language: Python 3.13
- Framework: FastAPI
- Dapr: Pub/Sub component (subscription + publishing), State component (tracking processed events)
- Database: Neon PostgreSQL (tasks table)

**Scaling:** Single replica ONLY (to avoid duplicate task creation)

**Deployment:**
```yaml
Replicas: 1 (MANDATORY - no horizontal scaling)
Resources:
  Requests: memory=128Mi, cpu=100m
  Limits: memory=256Mi, cpu=200m
Health Checks: /health endpoint
Idempotency: Use event_id to prevent duplicate processing
```

**Rationale:** Single replica prevents race conditions and duplicate task creation. Idempotency via event_id ensures exactly-once processing.

---

### 7.3 Audit Service (MANDATORY)

**Purpose:** Log all task operations for history/analytics

**Responsibilities:**
- Consume ALL events from "task-events" topic via Dapr
- Store every event in audit_log table (event sourcing)
- Provide query API for audit history (future enhancement)
- No business logic, just logging

**Technology:**
- Language: Python 3.13
- Framework: FastAPI
- Dapr: Pub/Sub component (subscription)
- Database: Neon PostgreSQL (audit_log table)

**Scaling:** Multiple replicas possible (consumer group shares load)

**Deployment:**
```yaml
Replicas: 2
Resources:
  Requests: memory=128Mi, cpu=100m
  Limits: memory=256Mi, cpu=200m
Health Checks: /health endpoint
```

**Rationale:** Dedicated audit service provides complete event history, enables analytics, and decouples audit concerns from business logic.

---

## 8. Dapr Integration

### 8.1 What is Dapr?

**Distributed Application Runtime:**
- Runs as sidecar container next to your application container
- Provides building blocks via HTTP/gRPC APIs
- Abstracts infrastructure (Kafka, DB, Secrets, State)
- Portable across clouds and platforms

**Benefits:**
- ✅ No infrastructure libraries in code (no Kafka client)
- ✅ Simple HTTP/gRPC APIs instead of complex SDKs
- ✅ Infrastructure changes without code changes
- ✅ Built-in resilience (retries, circuit breakers, timeouts)
- ✅ Observability (distributed tracing, metrics)

### 8.2 Dapr Building Blocks Used

**1. Pub/Sub (Kafka Abstraction) (MANDATORY)**

**Without Dapr:**
```python
from kafka import KafkaProducer
producer = KafkaProducer(
    bootstrap_servers="redpanda:9092",
    sasl_username="user",
    sasl_password="pass",
    ...
)
producer.send("task-events", event)
```

**With Dapr:**
```python
import httpx
await httpx.post(
    "http://localhost:3500/v1.0/publish/kafka-pubsub/task-events",
    json=event
)
```

**Benefits:**
- No Kafka library needed
- No connection strings in code
- Easy to switch brokers (change YAML, not code)
- Built-in retries and error handling

**2. State Management (MANDATORY)**

Store conversation state, processed event IDs, and application state via Dapr instead of direct DB calls for non-relational data.

```python
# Save state
await httpx.post(
    "http://localhost:3500/v1.0/state/statestore",
    json=[{"key": "processed-events", "value": ["event-1", "event-2"]}]
)

# Get state
response = await httpx.get(
    "http://localhost:3500/v1.0/state/statestore/processed-events"
)
```

**3. Service Invocation (MANDATORY)**

Frontend → Backend communication with built-in:
- Service discovery
- Retries
- Circuit breakers
- mTLS (mutual TLS)

```python
# Call backend service via Dapr
response = await httpx.post(
    "http://localhost:3500/v1.0/invoke/backend/method/api/tasks",
    json=task_data
)
```

**4. Bindings (Cron) (MANDATORY)**

Trigger reminder checks every 5 minutes automatically without cron jobs.

```yaml
# Dapr cron binding automatically calls /check-reminders endpoint
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: reminder-cron
spec:
  type: bindings.cron
  metadata:
    - name: schedule
      value: "*/5 * * * *"  # Every 5 minutes
```

**5. Secrets Management (MANDATORY)**

Retrieve API keys from Kubernetes secrets securely.

```python
# Get OpenAI API key from Kubernetes secret via Dapr
response = await httpx.get(
    "http://localhost:3500/v1.0/secrets/kubernetes-secrets/openai-api-key"
)
api_key = response.json()["openai-api-key"]
```

### 8.3 Dapr Components (MANDATORY)

**Component 1: kafka-pubsub**
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
  namespace: todo-app
spec:
  type: pubsub.kafka
  version: v1
  metadata:
    - name: brokers
      value: "redpanda-cluster:9092"  # Local: redpanda-cluster, Cloud: redpanda.cloud:9092
    - name: consumerGroup
      value: "todo-services"
    - name: authRequired
      value: "false"  # Local only, true for cloud
```

**Component 2: statestore**
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
  namespace: todo-app
spec:
  type: state.postgresql
  version: v1
  metadata:
    - name: connectionString
      secretKeyRef:
        name: app-secrets
        key: DATABASE_URL
```

**Component 3: kubernetes-secrets**
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kubernetes-secrets
  namespace: todo-app
spec:
  type: secretstores.kubernetes
  version: v1
  metadata:
    - name: vaultName
      value: "todo-app"
```

**Component 4: reminder-cron**
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: reminder-cron
  namespace: todo-app
spec:
  type: bindings.cron
  version: v1
  metadata:
    - name: schedule
      value: "*/5 * * * *"  # Every 5 minutes
    - name: direction
      value: "input"
```

**Rationale:** Dapr components provide declarative infrastructure configuration, enabling changes without code modifications.

---

## 9. Database Schema Extensions

### 9.1 Modified Tables

**tasks (Extended from Phase IV):**
```sql
-- Existing columns from Phase IV:
-- id, user_id, title, description, is_complete, created_at, updated_at

-- NEW columns for Phase V:
ALTER TABLE tasks ADD COLUMN priority VARCHAR(10) DEFAULT 'medium';
ALTER TABLE tasks ADD COLUMN tags TEXT[] DEFAULT '{}';
ALTER TABLE tasks ADD COLUMN due_date TIMESTAMP;
ALTER TABLE tasks ADD COLUMN recurring_pattern VARCHAR(20);
ALTER TABLE tasks ADD COLUMN recurring_enabled BOOLEAN DEFAULT false;
ALTER TABLE tasks ADD COLUMN parent_task_id INTEGER REFERENCES tasks(id);

-- Constraints
ALTER TABLE tasks ADD CONSTRAINT chk_priority
  CHECK (priority IN ('high', 'medium', 'low'));
ALTER TABLE tasks ADD CONSTRAINT chk_recurring_pattern
  CHECK (recurring_pattern IN ('daily', 'weekly', 'monthly') OR recurring_pattern IS NULL);

-- Indexes
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_tags ON tasks USING GIN(tags);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_tasks_recurring ON tasks(recurring_enabled) WHERE recurring_enabled = true;
CREATE INDEX idx_tasks_parent ON tasks(parent_task_id);
```

### 9.2 New Tables

**reminders (MANDATORY):**
```sql
CREATE TABLE reminders (
    id SERIAL PRIMARY KEY,
    task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    user_id TEXT NOT NULL,
    remind_at TIMESTAMP NOT NULL,
    sent BOOLEAN DEFAULT false,
    sent_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_reminders_task ON reminders(task_id);
CREATE INDEX idx_reminders_pending ON reminders(remind_at, sent) WHERE sent = false;
CREATE INDEX idx_reminders_user ON reminders(user_id);
```

**audit_log (MANDATORY):**
```sql
CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    event_id TEXT UNIQUE NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    user_id TEXT NOT NULL,
    task_id INTEGER,
    event_data JSONB NOT NULL,
    timestamp TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_audit_user ON audit_log(user_id, timestamp DESC);
CREATE INDEX idx_audit_task ON audit_log(task_id);
CREATE INDEX idx_audit_type ON audit_log(event_type);
CREATE INDEX idx_audit_timestamp ON audit_log(timestamp DESC);
```

**Rationale:** Schema extensions support advanced features while maintaining backward compatibility. Indexes optimize query performance for filtering, searching, and sorting.

---

## 10. Advanced Features Specification

### 10.1 Priorities (MANDATORY)

**Values:** high, medium (default), low

**AI Understanding:**
```
User: "Add high priority task to finish report"
→ Creates task with priority="high"

User: "Show me high priority tasks"
→ Filters tasks WHERE priority='high'

User: "Change priority to low"
→ Updates task priority='low'
```

**UI Representation:**
- High: 🔴 Red badge
- Medium: 🟡 Yellow badge
- Low: 🟢 Green badge

**Database:**
```sql
-- Query high priority tasks
SELECT * FROM tasks WHERE priority='high' AND is_complete=false;
```

---

### 10.2 Tags (MANDATORY)

**Format:** Array of strings (with or without # prefix)

**AI Understanding:**
```
User: "Add task with tag #work"
→ Creates task with tags=["work"]

User: "Tag this as #urgent and #important"
→ Updates task tags=["urgent", "important"]

User: "Show me all #work tasks"
→ Filters tasks WHERE 'work' = ANY(tags)

User: "Remove tag #urgent"
→ Updates task, removes "urgent" from tags array
```

**Use Cases:**
- Categorization (#work, #personal, #health)
- Context (#meeting, #email, #call)
- Urgency (#urgent, #later)

**Database:**
```sql
-- PostgreSQL array operations
INSERT INTO tasks (tags) VALUES (ARRAY['work', 'urgent']);
UPDATE tasks SET tags = array_append(tags, 'important') WHERE id=1;
SELECT * FROM tasks WHERE 'work' = ANY(tags);
```

---

### 10.3 Search, Filter, Sort (MANDATORY)

**Search (Full-Text):**
```sql
SELECT * FROM tasks
WHERE user_id = ?
AND (title ILIKE ? OR description ILIKE ?)
ORDER BY created_at DESC;
```

**AI Understanding:**
```
User: "Search for meeting"
→ WHERE (title ILIKE '%meeting%' OR description ILIKE '%meeting%')
```

**Filter (Multi-Criteria):**
```sql
-- By priority
WHERE priority = 'high'

-- By tags
WHERE 'work' = ANY(tags)

-- By status
WHERE is_complete = false

-- By due date
WHERE due_date >= NOW() AND due_date <= NOW() + INTERVAL '7 days'

-- Combined
WHERE priority = 'high'
  AND 'work' = ANY(tags)
  AND is_complete = false
  AND due_date IS NOT NULL
```

**Sort (Multiple Options):**
```sql
-- By due date (ascending, nulls last)
ORDER BY due_date ASC NULLS LAST

-- By priority (high→medium→low)
ORDER BY
  CASE priority
    WHEN 'high' THEN 1
    WHEN 'medium' THEN 2
    WHEN 'low' THEN 3
  END

-- By created date (newest first)
ORDER BY created_at DESC

-- By title (alphabetical)
ORDER BY title ASC
```

**AI Understanding:**
```
User: "Show high priority work tasks sorted by due date"
→ WHERE priority='high' AND 'work'=ANY(tags)
   ORDER BY due_date ASC NULLS LAST
```

---

### 10.4 Recurring Tasks (MANDATORY)

**Patterns:**
- daily: Every day
- weekly: Every week (same day)
- monthly: Every month (same date)

**Implementation Flow:**
```
1. User completes recurring task
2. Backend publishes task.completed event
3. Recurring Task Service receives event
4. Service checks recurring_enabled=true
5. Service calculates next occurrence date
6. Service creates new task instance (copies all fields)
7. Service publishes task.created event for new task
8. Audit Service logs both events
```

**Calculation Logic:**
```python
def calculate_next_date(due_date: datetime, pattern: str) -> datetime:
    if pattern == "daily":
        return due_date + timedelta(days=1)
    elif pattern == "weekly":
        return due_date + timedelta(weeks=1)
    elif pattern == "monthly":
        return due_date + relativedelta(months=1)
    else:
        raise ValueError(f"Invalid pattern: {pattern}")
```

**AI Understanding:**
```
User: "Create weekly task for team meeting every Monday at 10am"
→ Creates task with:
   - title="Team meeting"
   - recurring_pattern="weekly"
   - recurring_enabled=true
   - due_date=next Monday 10:00

User completes task on Monday:
→ Recurring Service creates next Monday's task automatically
```

**Database:**
```sql
-- Parent-child relationship
SELECT * FROM tasks WHERE parent_task_id = 123;  -- All occurrences

-- Recurring tasks only
SELECT * FROM tasks WHERE recurring_enabled = true;
```

---

### 10.5 Due Dates & Reminders (MANDATORY)

**Due Date:**
```python
due_date: datetime  # When task should be completed
```

**Reminder:**
```python
remind_at: datetime  # When to send notification
# Typically: due_date - remind_before (e.g., 1 day before, 1 hour before)
```

**Implementation Flow:**
```
1. User: "Add task 'Submit report' due Friday with reminder 1 day before"

2. Backend (MCP tool):
   - Creates task with due_date=Friday
   - Creates reminder with remind_at=Thursday
   - Publishes task.created event
   - Publishes reminder.scheduled event

3. Notification Service:
   - Dapr cron binding triggers /check-reminders every 5 minutes
   - Queries: SELECT * FROM reminders WHERE remind_at <= NOW() AND sent=false
   - For each reminder:
     - Sends notification (console log for MVP)
     - Updates: UPDATE reminders SET sent=true, sent_at=NOW() WHERE id=?

4. User receives notification on Thursday (1 day before Friday deadline)
```

**AI Understanding:**
```
User: "Remind me 2 hours before the meeting"
→ remind_at = due_date - timedelta(hours=2)

User: "Add task due tomorrow at 5pm with morning reminder"
→ due_date = tomorrow at 17:00
   remind_at = tomorrow at 09:00
```

**Database:**
```sql
-- Pending reminders
SELECT r.*, t.title, t.user_id
FROM reminders r
JOIN tasks t ON r.task_id = t.id
WHERE r.remind_at <= NOW() AND r.sent = false;

-- Sent reminders for user
SELECT * FROM reminders WHERE user_id='user-abc' AND sent=true;
```

---

## 11. Cloud Deployment Options

### 11.1 DigitalOcean (DOKS) - Recommended

**Advantages:**
- $200 free credit (60 days for new accounts)
- Simple, clean UI
- Good documentation and tutorials
- Managed Kubernetes (DOKS)
- Container Registry included
- Predictable pricing

**Pricing:**
- DOKS: $36/month (3 nodes, 2GB RAM each)
- Container Registry: $5/month (5GB)
- Load Balancer: $12/month
- Total: ~$53/month (covered by free credit)

**Setup:**
```bash
1. Sign up: digitalocean.com
2. Create DOKS cluster (3 nodes, basic)
3. doctl kubernetes cluster kubeconfig save <cluster-name>
4. kubectl apply -f k8s/
5. Access via LoadBalancer IP
```

**Rationale:** DigitalOcean offers the best balance of simplicity, pricing, and developer experience for learning cloud deployment.

---

### 11.2 Google Cloud (GKE)

**Advantages:**
- $300 free credit (90 days for new accounts)
- Best Kubernetes experience (K8s origin)
- Industry standard
- Excellent documentation
- GKE Autopilot (fully managed)

**Pricing:**
- GKE Standard: ~$75/month (3 nodes)
- GKE Autopilot: Pay per pod (~$40/month)
- Artifact Registry: Free tier (0.5GB)
- Load Balancer: ~$18/month

**Setup:**
```bash
1. Sign up: cloud.google.com/free
2. Create GKE cluster (Autopilot recommended)
3. gcloud container clusters get-credentials <cluster>
4. kubectl apply -f k8s/
5. Deploy
```

**Rationale:** GCP provides the most production-like Kubernetes experience with extensive features and best practices.

---

### 11.3 Azure (AKS)

**Advantages:**
- $200 credit (30 days for new accounts)
- Enterprise features
- Microsoft ecosystem integration
- Active Directory integration
- Good for Windows developers

**Pricing:**
- AKS: Control plane free, pay for nodes (~$70/month)
- Container Registry: $5/month
- Load Balancer: ~$25/month

**Setup:**
```bash
1. Sign up: azure.microsoft.com/free
2. Create AKS cluster
3. az aks get-credentials --resource-group <rg> --name <cluster>
4. kubectl apply -f k8s/
5. Deploy
```

**Rationale:** Azure provides enterprise-grade features and is ideal for those in Microsoft ecosystems.

---

## 12. CI/CD Pipeline

### 12.1 GitHub Actions Workflow (MANDATORY)

**File:** `.github/workflows/deploy.yml`

**Triggers:**
- Push to main branch
- Pull request to main

**Steps:**
1. **Checkout code** - Clone repository
2. **Run tests** - pytest (backend), jest (frontend)
3. **Build Docker images** - Frontend, backend, microservices
4. **Push to registry** - DigitalOcean Container Registry or others
5. **Update K8s deployments** - kubectl set image or helm upgrade
6. **Verify health checks** - Wait for pods ready, health endpoints

**Example Workflow:**
```yaml
name: Deploy to DOKS

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run backend tests
        run: cd backend && pytest
      - name: Run frontend tests
        run: cd frontend && npm test

  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build and push images
        run: |
          docker build -t registry.digitalocean.com/todo/frontend:${{ github.sha }} ./frontend
          docker build -t registry.digitalocean.com/todo/backend:${{ github.sha }} ./backend
          docker push registry.digitalocean.com/todo/frontend:${{ github.sha }}

  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - name: Update Kubernetes
        run: |
          kubectl set image deployment/frontend frontend=registry.digitalocean.com/todo/frontend:${{ github.sha }}
          kubectl rollout status deployment/frontend
```

**Rationale:** Automated CI/CD enables continuous delivery, reduces manual errors, and provides fast feedback on deployments.

---

## 13. Quality Gates

### 13.1 Part A Completion (Features) (MANDATORY)

- [ ] Priority field working (high/medium/low)
- [ ] Tags field working (array of strings)
- [ ] Search working (by title/description)
- [ ] Filter working (by priority, tags, status)
- [ ] Sort working (by date, priority)
- [ ] Recurring tasks working (daily/weekly/monthly)
- [ ] Due dates working
- [ ] Reminders working (notifications sent)
- [ ] AI understands all new commands
- [ ] Database schema updated (all migrations applied)
- [ ] All Phase IV features still working

### 13.2 Part B Completion (Local Deployment) (MANDATORY)

- [ ] Kafka/Redpanda running locally (Docker or Minikube)
- [ ] Backend publishes events to Kafka
- [ ] Notification Service consuming and working
- [ ] Recurring Task Service consuming and working
- [ ] Audit Service consuming and working
- [ ] All services deployed to Minikube
- [ ] Dapr installed and configured
- [ ] Dapr sidecars injected automatically
- [ ] End-to-end event flow working (create task → event → consumer)
- [ ] No errors in logs (kubectl logs)
- [ ] Can scale services independently

### 13.3 Part C Completion (Cloud Deployment) (MANDATORY)

- [ ] Cloud K8s cluster created (DOKS/GKE/AKS)
- [ ] Redpanda Cloud configured (or managed Kafka)
- [ ] All services deployed to cloud
- [ ] Dapr production setup (production components)
- [ ] CI/CD pipeline working (GitHub Actions)
- [ ] Application accessible via public URL/LoadBalancer IP
- [ ] Monitoring configured (logs viewable, metrics available)
- [ ] TLS/HTTPS configured (optional but recommended)
- [ ] Demo video created (<90 seconds)
- [ ] Documentation complete (README, ARCHITECTURE.md)

---

## 14. Deliverables

### 14.1 Code Deliverables (MANDATORY)

```
phase05/
├── frontend/ (Phase IV + minor updates)
│   ├── Dockerfile
│   └── ... (existing files)
├── backend/ (Enhanced with Kafka publishing)
│   ├── Dockerfile
│   ├── kafka_publisher.py (NEW - Dapr pub/sub)
│   └── ... (existing files)
├── notification-service/ (NEW)
│   ├── Dockerfile
│   ├── main.py
│   ├── requirements.txt
│   └── README.md
├── recurring-service/ (NEW)
│   ├── Dockerfile
│   ├── main.py
│   ├── requirements.txt
│   └── README.md
├── audit-service/ (NEW)
│   ├── Dockerfile
│   ├── main.py
│   ├── requirements.txt
│   └── README.md
├── k8s/ (Updated manifests)
│   ├── namespace.yaml
│   ├── configmap.yaml
│   ├── secrets.yaml (template, not committed)
│   ├── frontend-deployment.yaml
│   ├── backend-deployment.yaml
│   ├── notification-deployment.yaml (NEW)
│   ├── recurring-deployment.yaml (NEW)
│   ├── audit-deployment.yaml (NEW)
│   ├── redpanda-deployment.yaml (local only)
│   └── services.yaml
├── dapr-components/ (NEW)
│   ├── kafka-pubsub.yaml
│   ├── statestore.yaml
│   ├── secrets.yaml
│   └── cron-binding.yaml
├── .github/workflows/ (CI/CD)
│   └── deploy.yml
├── docker-compose.yml (Local testing)
├── migrations/ (Database migrations)
│   ├── 001_add_priority_tags.sql
│   └── 002_add_recurring.sql
└── README.md (Updated with full setup)
```

### 14.2 Documentation (MANDATORY)

- [ ] `.specify/memory/constitution.md` - This file (Phase V constitution)
- [ ] `specs/event-driven-microservices/spec.md` - Detailed specifications
- [ ] `specs/event-driven-microservices/plan.md` - Implementation roadmap
- [ ] `README.md` - Comprehensive setup guide (local + cloud)
- [ ] `ARCHITECTURE.md` - System design and event flows
- [ ] `CLAUDE.md` - AI development log
- [ ] `history/prompts/` - Prompt History Records
- [ ] `history/adr/` - Architecture Decision Records
- [ ] Each microservice has its own README.md

### 14.3 Demo (MANDATORY)

- [ ] Demo video (<90 seconds)
- [ ] Shows all advanced features (priorities, tags, recurring, reminders)
- [ ] Shows event-driven architecture (logs showing events)
- [ ] Shows microservices (3 new services running)
- [ ] Shows cloud deployment (public URL accessible)
- [ ] Shows scaling capabilities (kubectl scale demo)
- [ ] Narrated or captioned

---

## 15. Success Criteria

**Phase V is complete when:**

✅ **Features:**
- All intermediate features working (priorities, tags, search, filter, sort)
- All advanced features working (recurring tasks, due dates, reminders)
- AI understands all new natural language commands
- Database schema updated with new columns and tables
- All Phase IV features still functional

✅ **Architecture:**
- Event-driven architecture implemented
- Kafka publishing/consuming working end-to-end
- 3 microservices deployed and functional
- Dapr integration complete (sidecars, components)
- Event flows validated (create task → events → consumers → actions)

✅ **Local Deployment:**
- Working on Minikube with local Redpanda
- All services communicating via Kafka
- Dapr sidecars running
- No errors in logs
- Can demonstrate event flow

✅ **Cloud Deployment:**
- Deployed to cloud (DOKS/GKE/AKS)
- Redpanda Cloud or managed Kafka configured
- CI/CD pipeline operational (GitHub Actions)
- Public URL accessible
- Production Dapr setup
- Monitoring and logging configured

✅ **Documentation:**
- All specs complete (spec.md, plan.md, tasks.md)
- README comprehensive (setup, architecture, usage)
- ARCHITECTURE.md documents event flows
- Each service documented
- Constitution updated for Phase V

✅ **Demonstration:**
- Demo video created (<90 seconds)
- Shows features, architecture, deployment
- Public GitHub repository with all artifacts
- Accessible public URL

**Ultimate Success:** The project demonstrates professional-grade event-driven microservices using Kafka, Dapr, and cloud Kubernetes. It showcases the ability to design event-driven systems, implement asynchronous communication, build independent microservices, and deploy to production cloud environments. The deployment is production-ready, scalable, resilient, observable, and suitable for portfolio presentation.

---

## 16. Optional Enhancements

**If time permits:**
- [ ] WebSocket service for real-time updates (task-updates topic consumer)
- [ ] Email notifications (SendGrid/SES integration)
- [ ] Push notifications (Firebase Cloud Messaging)
- [ ] Analytics dashboard (event data visualization)
- [ ] Advanced search (Elasticsearch integration)
- [ ] Rate limiting (API gateway)
- [ ] API versioning (v1, v2)
- [ ] GraphQL API (alternative to REST)
- [ ] Mobile app (React Native)
- [ ] Metrics dashboard (Prometheus + Grafana)
- [ ] Distributed tracing (Jaeger)
- [ ] Chaos engineering tests (failure scenarios)

---

## Governance

**Constitutional Authority (MANDATORY):**

This constitution supersedes all other development practices and guidelines. When conflicts arise between this constitution and other documentation, this constitution takes precedence.

**Amendment Process:**

Amendments to this constitution MUST follow this process:
1. Proposed change documented with rationale
2. Impact analysis on existing specifications, code, and deliverables
3. Migration plan created if breaking changes required
4. Approval obtained before implementation
5. Version number incremented according to semantic versioning
6. All dependent artifacts updated for consistency

**Semantic Versioning:**
- **MAJOR (X.0.0):** Backward-incompatible changes, principle removals, governance restructuring, architectural paradigm shifts (e.g., Phase IV → Phase V: direct communication → event-driven)
- **MINOR (4.X.0):** New principles added, sections expanded, non-breaking additions
- **PATCH (4.0.X):** Clarifications, typo fixes, wording improvements, non-semantic changes

**Compliance Enforcement (MANDATORY):**

All development work MUST verify compliance with this constitution:
- All pull requests MUST reference relevant constitutional principles
- Code reviews MUST verify adherence to security, quality, and technical standards
- Any deviations MUST be justified and documented
- Non-compliance is grounds for work rejection

**Development Guidance:**

For runtime development guidance and AI assistant instructions, see `CLAUDE.md` in the repository root. This file contains operational procedures, tool usage, and workflow details that implement the principles established in this constitution.

**Version Information:**

**Version**: 4.0.0
**Ratified**: 2026-01-23 (Phase III constitution)
**Last Amended**: 2026-02-05 (Phase V update)
**Status**: Active - Phase V Event-Driven Microservices Ready
**Previous Version**: 3.0.0 (Phase IV - Kubernetes Deployment)
