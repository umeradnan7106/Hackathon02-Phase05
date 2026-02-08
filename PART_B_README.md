# Phase V - Part B: Event-Driven Architecture

**Status:** ✅ Implementation Complete
**Date:** 2026-02-05
**Architecture:** Microservices + Event-Driven + Dapr + Kafka

---

## 🎯 What We Built

Part B transforms the monolithic todo app into a distributed, event-driven microservice architecture with:

- **Event Publishing**: Backend publishes domain events to Kafka
- **3 Microservices**: Independent services consuming events
- **Dapr Sidecar Pattern**: Simplified pub/sub and state management
- **Redpanda**: Kafka-compatible message broker
- **Redis**: State store for idempotency tracking

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (React)                         │
│                         Port: 3000                               │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Backend Service (FastAPI)                     │
│                         Port: 8000                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ MCP Tools: add_task, complete_task, update_task, etc.    │  │
│  └──────────────────────┬───────────────────────────────────┘  │
│                         │                                        │
│  ┌──────────────────────▼───────────────────────────────────┐  │
│  │ Kafka Publisher: publish_task_created/completed/etc.     │  │
│  └──────────────────────┬───────────────────────────────────┘  │
└─────────────────────────┼────────────────────────────────────────┘
                          │
                          │ Events (CloudEvents format)
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│               Redpanda (Kafka) - Topic: task-events             │
│                         Port: 9092                               │
└─────┬─────────────────┬─────────────────┬───────────────────────┘
      │                 │                 │
      │                 │                 │
      ▼                 ▼                 ▼
┌─────────────┐   ┌─────────────┐   ┌─────────────┐
│Notification │   │  Recurring  │   │   Audit     │
│  Service    │   │   Service   │   │  Service    │
│  Port: 8001 │   │  Port: 8002 │   │ Port: 8003  │
└─────────────┘   └─────────────┘   └─────────────┘
      │                 │                 │
      └─────────────────┴─────────────────┘
                        │
                        ▼
              PostgreSQL Database
              (shared by all services)
```

---

## 📦 Components

### 1. Backend Service (Port 8000)
**Location:** `backend/`

**Responsibilities:**
- Handle user requests via FastAPI
- Execute MCP tools (CRUD operations)
- Publish events to Kafka after every action

**Events Published:**
- `task.created` - When a task is added
- `task.completed` - When a task is marked complete
- `task.updated` - When a task is modified
- `task.deleted` - When a task is removed

**Key Files:**
- `backend/kafka_publisher.py` - Event publishing logic
- `backend/mcp_server.py` - MCP tools with event publishing

---

### 2. Notification Service (Port 8001)
**Location:** `notification-service/`

**Responsibilities:**
- Check for due reminders every 60 seconds
- Send notifications when reminders are due
- Mark reminders as sent in database

**Notification Methods:**
- ✅ Console logging (implemented)
- 🚧 Email (placeholder)
- 🚧 Push notifications (placeholder)

**Key Features:**
- Idempotent reminder sending
- Periodic polling (60s interval)
- Health check endpoint

---

### 3. Recurring Task Service (Port 8002)
**Location:** `recurring-service/`

**Responsibilities:**
- Listen for `task.completed` events
- Check if completed task has `recurring_enabled=true`
- Calculate next due date based on `recurring_pattern`
- Create new task as next occurrence

**Recurring Patterns:**
- `daily` - Next day
- `weekly` - +7 days
- `monthly` - +30 days

**Key Features:**
- Automatic task recreation
- Parent-child task linking
- Preserves all task properties (title, description, priority, tags)

---

### 4. Audit Service (Port 8003)
**Location:** `audit-service/`

**Responsibilities:**
- Listen for ALL task events
- Write every event to `audit_log` table
- Provide audit trail API

**Key Features:**
- Idempotent event processing (uses `event_id`)
- Full audit trail for compliance
- Query API for task history

**Endpoints:**
- `GET /audit/{task_id}` - Get all events for a task
- `GET /metrics` - Event counts by type

---

### 5. Redpanda (Kafka) (Port 9092)
**Location:** `docker-compose.yml`

**Responsibilities:**
- Message broker for event streaming
- Kafka-compatible API
- Topic: `task-events`

---

### 6. Redis (Port 6379)
**Location:** `docker-compose.yml`

**Responsibilities:**
- State store for Dapr
- Cache for processed event IDs (idempotency)

---

### 7. Dapr Sidecars
**Location:** Each service has a Dapr sidecar container

**Responsibilities:**
- Simplify pub/sub interactions
- Provide observability
- State management

**Configuration:**
- `k8s/dapr-components/kafka-pubsub.yaml` - Kafka pub/sub component
- `k8s/dapr-components/statestore.yaml` - Redis state store
- `k8s/dapr-components/dapr-config.yaml` - Global Dapr settings

---

## 🚀 How to Run

### Prerequisites
- Docker and Docker Compose installed
- Database URL configured in `.env`
- Ports 3000, 8000-8003, 9092, 6379 available

### Step 1: Set Environment Variables
```bash
# Create .env file
cat > .env << EOF
DATABASE_URL=postgresql://user:password@host/database
GEMINI_API_KEY=your_api_key
BETTER_AUTH_SECRET=your_secret
EOF
```

### Step 2: Start All Services
```bash
docker-compose up --build
```

This starts:
- ✅ Frontend (port 3000)
- ✅ Backend (port 8000)
- ✅ Redpanda (port 9092)
- ✅ Redis (port 6379)
- ✅ Notification Service (port 8001)
- ✅ Recurring Service (port 8002)
- ✅ Audit Service (port 8003)
- ✅ All Dapr sidecars

### Step 3: Verify Services
```bash
# Check backend
curl http://localhost:8000/health

# Check notification service
curl http://localhost:8001/health

# Check recurring service
curl http://localhost:8002/health

# Check audit service
curl http://localhost:8003/health

# Check Redpanda
docker exec redpanda rpk topic list
```

---

## 🧪 Testing Event-Driven Features

### Test 1: Task Creation Event
```bash
# Create a task through chat
# Expected: audit_log shows task.created event
curl http://localhost:8003/audit/1
```

### Test 2: Recurring Task
```bash
# 1. Create recurring weekly task
# Chat: "Create weekly task for team standup every Monday"

# 2. Complete the task
# Chat: "Complete task 1"

# 3. Check for new task created
# Chat: "Show all tasks"
# Expected: New task with parent_task_id=1 and due_date=+7 days
```

### Test 3: Reminder
```bash
# 1. Create task with reminder
# Chat: "Add task to submit report due Friday, remind me 1 day before"

# 2. Wait for reminder time
# Expected: Notification service logs reminder to console

# 3. Check reminder was sent
# Query database: SELECT * FROM reminders WHERE sent=true;
```

### Test 4: Audit Trail
```bash
# 1. Perform multiple actions on a task
# Create → Update priority → Update tags → Complete → Delete

# 2. Query audit trail
curl http://localhost:8003/audit/1

# Expected: 5 events logged
```

---

## 📊 Monitoring

### Service Health Checks
```bash
# Backend
curl http://localhost:8000/health

# Notification Service
curl http://localhost:8001/health
curl http://localhost:8001/metrics

# Recurring Service
curl http://localhost:8002/health
curl http://localhost:8002/metrics

# Audit Service
curl http://localhost:8003/health
curl http://localhost:8003/metrics
```

### Kafka Monitoring
```bash
# List topics
docker exec redpanda rpk topic list

# Consume messages from task-events
docker exec redpanda rpk topic consume task-events

# Check consumer groups
docker exec redpanda rpk group list
```

### Redis Monitoring
```bash
# Connect to Redis
docker exec -it redis redis-cli

# Check keys
KEYS *

# Get processed event IDs
KEYS event:*
```

---

## 🔧 Troubleshooting

### Issue: Events not being published
**Solution:**
1. Check backend logs: `docker logs todo-backend`
2. Verify Kafka connection: `docker logs redpanda`
3. Check event publisher initialization

### Issue: Microservice not consuming events
**Solution:**
1. Check service logs: `docker logs notification-service`
2. Verify consumer group: `docker exec redpanda rpk group list`
3. Check topic exists: `docker exec redpanda rpk topic list`

### Issue: Recurring task not created
**Solution:**
1. Check recurring service logs: `docker logs recurring-service`
2. Verify task has `recurring_enabled=true` and `recurring_pattern`
3. Check database for parent_task_id links

### Issue: Reminders not sending
**Solution:**
1. Check notification service logs: `docker logs notification-service`
2. Verify reminder has `sent=false` and `remind_at <= now()`
3. Check 60s polling loop is running

---

## 📈 Performance

### Scalability
- **Microservices**: Can scale independently
- **Kafka**: Handles high-throughput event streaming
- **Stateless**: Services are stateless (except Redis cache)

### Reliability
- **Event Idempotency**: Uses `event_id` to prevent duplicate processing
- **At-least-once Delivery**: Kafka guarantees
- **Circuit Breaker**: Event publishing failures don't fail user requests

### Observability
- **Health Checks**: All services expose `/health` endpoint
- **Metrics**: All services expose `/metrics` endpoint
- **Audit Trail**: Full event history in audit_log table

---

## 🎯 Next Steps (Part C)

Part C will deploy this to the cloud:
- **Kubernetes**: Deploy to cloud K8s cluster (GKE/EKS/AKS)
- **Redpanda Cloud**: Replace local Redpanda with managed service
- **CI/CD**: GitHub Actions pipeline
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK stack

---

## 📝 Tasks Completed

### T089-T091: Dapr Components ✅
- ✅ kafka-pubsub.yaml
- ✅ statestore.yaml
- ✅ dapr-config.yaml

### T099-T109: Event Publishing ✅
- ✅ kafka_publisher.py created
- ✅ Event publishing in add_task
- ✅ Event publishing in complete_task
- ✅ Event publishing in update_task
- ✅ Event publishing in delete_task

### T110-T126: Notification Service ✅
- ✅ main.py with reminder checking
- ✅ Kafka consumer
- ✅ Console notifications
- ✅ Dockerfile

### T127-T148: Recurring Task Service ✅
- ✅ main.py with task recreation
- ✅ Kafka consumer for task.completed
- ✅ Due date calculation
- ✅ Dockerfile

### T149-T163: Audit Service ✅
- ✅ main.py with event logging
- ✅ Kafka consumer for all events
- ✅ Idempotency tracking
- ✅ Audit trail API
- ✅ Dockerfile

### Infrastructure ✅
- ✅ docker-compose.yml with all services
- ✅ Redpanda configuration
- ✅ Redis configuration
- ✅ Dapr sidecars

---

## ✅ Summary

**Part B - Event-Driven Architecture: COMPLETE!** 🎉

- ✅ Kafka event publishing in backend
- ✅ 3 microservices consuming events
- ✅ Dapr integration for simplified messaging
- ✅ Docker Compose for local development
- ✅ Full observability (health checks, metrics)
- ✅ Idempotent event processing
- ✅ Ready for Kubernetes deployment (Part C)

**All 75 Part B tasks implemented and ready to test!**
