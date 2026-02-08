# Quick Start Guide - Phase V Part B

Get up and running with the event-driven architecture in 5 minutes!

---

## 🚀 Step 1: Environment Setup

Create `.env` file in `phase05/` directory:

```bash
DATABASE_URL=your_neon_postgres_url
GEMINI_API_KEY=your_gemini_api_key
BETTER_AUTH_SECRET=your_auth_secret
```

---

## 🐳 Step 2: Start All Services

```bash
# Navigate to phase05 directory
cd phase05

# Start everything with Docker Compose
docker-compose up --build

# Wait for all containers to be healthy (~2 minutes)
```

**Services Starting:**
- ✅ Frontend (port 3000)
- ✅ Backend (port 8000)
- ✅ Redpanda/Kafka (port 9092)
- ✅ Redis (port 6379)
- ✅ Notification Service (port 8001)
- ✅ Recurring Service (port 8002)
- ✅ Audit Service (port 8003)

---

## ✅ Step 3: Verify Services

Open new terminal:

```bash
# Check all services are healthy
curl http://localhost:8000/health  # Backend
curl http://localhost:8001/health  # Notification
curl http://localhost:8002/health  # Recurring
curl http://localhost:8003/health  # Audit

# All should return: {"status": "healthy", ...}
```

---

## 🧪 Step 4: Test Event-Driven Features

### Test 1: Recurring Tasks (2 minutes)

1. **Open frontend**: http://localhost:3000
2. **Login** with your account
3. **Chat**: "Create weekly task for team standup"
4. **Chat**: "Show all tasks" - You should see task #1
5. **Chat**: "Complete task 1"
6. **Wait 5 seconds** (for event processing)
7. **Chat**: "Show all tasks" - You should see task #1 (completed) AND task #2 (new, due +7 days)

**✅ SUCCESS!** Recurring task was auto-created!

### Test 2: Reminders (1 minute)

1. **Chat**: "Add task to submit report due tomorrow at 3pm, remind me 2 hours before"
2. **Check database**:
   ```bash
   # Task created with due_date
   # Reminder created with remind_at = due_date - 2 hours
   ```
3. **Wait for reminder time** (or manually update remind_at to test immediately)
4. **Check notification service logs**:
   ```bash
   docker logs notification-service
   # Should see: "🔔 REMINDER NOTIFICATION"
   ```

**✅ SUCCESS!** Reminder was sent!

### Test 3: Audit Trail (1 minute)

1. **Perform actions**:
   - "Add task to buy groceries"
   - "Update task priority to high"
   - "Add tag #urgent"
   - "Complete the task"

2. **Query audit**:
   ```bash
   curl http://localhost:8003/audit/1
   ```

3. **See 4 events**:
   - task.created
   - task.updated (priority)
   - task.updated (tags)
   - task.completed

**✅ SUCCESS!** Full audit trail captured!

---

## 📊 Step 5: Monitor Events (Optional)

### Watch Events in Real-Time

```bash
# Open new terminal
docker exec -it redpanda rpk topic consume task-events

# Now create/update/complete tasks in the frontend
# You'll see events streaming in CloudEvents format:
# {
#   "id": "uuid",
#   "type": "task.created",
#   "source": "todo-backend",
#   "data": {...}
# }
```

### Check Service Metrics

```bash
# Notification service
curl http://localhost:8001/metrics
# {"total_reminders": 5, "sent_reminders": 2, "pending_reminders": 3}

# Recurring service
curl http://localhost:8002/metrics
# {"total_recurring_tasks": 3, "active_recurring_tasks": 2}

# Audit service
curl http://localhost:8003/metrics
# {"total_events_logged": 15, "events_by_type": {...}}
```

---

## 🐛 Troubleshooting

### Services won't start
```bash
# Check logs
docker-compose logs backend
docker-compose logs notification-service

# Common issues:
# 1. Port conflicts - check ports 3000, 8000-8003, 9092, 6379 are free
# 2. Database URL - verify DATABASE_URL in .env is correct
# 3. Memory - Docker needs at least 4GB RAM for all services
```

### Events not being processed
```bash
# Check Kafka is running
docker exec redpanda rpk cluster health

# Check consumer groups
docker exec redpanda rpk group list
# Should see: notification-service, recurring-service, audit-service

# Check service logs
docker logs notification-service -f
docker logs recurring-service -f
docker logs audit-service -f
```

### Recurring task not created
```bash
# 1. Verify task has recurring_enabled=true
# Chat: "Show task 1"

# 2. Check recurring service logs
docker logs recurring-service -f

# 3. Complete the task again
# Chat: "Complete task 1"

# 4. Check for events
docker exec redpanda rpk topic consume task-events
```

---

## 🛑 Stop Services

```bash
# Stop all containers
docker-compose down

# Stop and remove volumes (fresh start)
docker-compose down -v
```

---

## 📚 Next Steps

### Explore More
- Read `PART_B_README.md` for architecture details
- Read `PART_B_COMPLETED.md` for implementation summary
- Check service code in `notification-service/`, `recurring-service/`, `audit-service/`

### Test Advanced Scenarios
- Create multiple recurring patterns (daily, weekly, monthly)
- Set reminders on multiple tasks
- Query audit trail for specific users
- Load test with many tasks

### Deploy to Cloud (Part C)
- Follow Part C guide to deploy to Kubernetes
- Setup Redpanda Cloud
- Configure monitoring and logging
- Build CI/CD pipeline

---

## ✅ Summary

**You now have a fully functional event-driven microservices architecture running locally!**

- 🟢 3 microservices consuming events
- 🟢 Kafka event streaming
- 🟢 Dapr service mesh
- 🟢 Full observability
- 🟢 Idempotent processing
- 🟢 Docker Compose orchestration

**Happy testing!** 🎉
