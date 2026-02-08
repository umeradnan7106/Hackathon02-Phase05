# Kubernetes Quick Reference - Phase IV

## Common Commands

### Check Status

```bash
# All resources
kubectl get all -n todo-app

# Pods only
kubectl get pods -n todo-app

# Services
kubectl get svc -n todo-app

# Detailed pod info
kubectl describe pod <pod-name> -n todo-app
```

### View Logs

```bash
# Frontend logs (all pods)
kubectl logs -n todo-app -l app=frontend --tail=50

# Backend logs (all pods)
kubectl logs -n todo-app -l app=backend --tail=50

# Specific pod
kubectl logs -n todo-app <pod-name>

# Follow logs (stream)
kubectl logs -n todo-app -l app=frontend -f
```

### Scaling

```bash
# Scale frontend
kubectl scale deployment frontend-deployment --replicas=5 -n todo-app

# Scale backend
kubectl scale deployment backend-deployment --replicas=10 -n todo-app

# Check replicas
kubectl get deployment -n todo-app
```

### Rolling Updates

```bash
# Build new version
docker build -t todo-frontend:v2 ./frontend

# Update deployment
kubectl set image deployment/frontend-deployment frontend=todo-frontend:v2 -n todo-app

# Monitor rollout
kubectl rollout status deployment/frontend-deployment -n todo-app

# Check history
kubectl rollout history deployment/frontend-deployment -n todo-app

# Rollback
kubectl rollout undo deployment/frontend-deployment -n todo-app
```

### Debugging

```bash
# Pod events
kubectl describe pod <pod-name> -n todo-app | grep Events -A 20

# Port forward (access pod directly)
kubectl port-forward -n todo-app <pod-name> 8000:8000

# Execute command in pod
kubectl exec -n todo-app <pod-name> -- <command>

# Interactive shell
kubectl exec -it -n todo-app <pod-name> -- /bin/sh
```

### Configuration

```bash
# View ConfigMap
kubectl get configmap app-config -n todo-app -o yaml

# View Secret (base64 encoded)
kubectl get secret app-secrets -n todo-app -o yaml

# Update ConfigMap
kubectl edit configmap app-config -n todo-app
# Then restart pods: kubectl rollout restart deployment/frontend-deployment -n todo-app
```

### Cleanup

```bash
# Delete all resources (cascading delete)
kubectl delete namespace todo-app

# Delete specific resources
kubectl delete deployment frontend-deployment -n todo-app
kubectl delete service frontend-service -n todo-app

# Remove local images
docker rmi todo-frontend:v1 todo-frontend:v2 todo-backend:v1
```

## Verification Checklist

After deployment, verify:

- [ ] 5 pods Running (2 frontend, 3 backend): `kubectl get pods -n todo-app`
- [ ] All pods Ready (1/1): `kubectl get pods -n todo-app`
- [ ] Frontend accessible: http://localhost:30000
- [ ] Backend health check: `kubectl logs -n todo-app -l app=backend | grep "healthy"`
- [ ] No CrashLoopBackOff pods: `kubectl get pods -n todo-app`
- [ ] Services have endpoints: `kubectl describe svc -n todo-app`

## Tested Scenarios

✅ **Containerization**: Docker images built and tested locally
✅ **Deployment**: All pods Running and Ready
✅ **Self-Healing**: Deleted pod auto-recreated in 35s
✅ **Scaling**: Frontend 2→5→2, Backend 3→10→3 (zero downtime)
✅ **Load Balancing**: 200 concurrent requests distributed across pods
✅ **Rolling Updates**: v1→v2 with 35/35 requests successful (zero downtime)
✅ **Rollback**: v2→v1 completed successfully

## Current Deployment

```bash
# Check current state
kubectl get all -n todo-app

# Access application
open http://localhost:30000  # macOS
start http://localhost:30000  # Windows
xdg-open http://localhost:30000  # Linux
```
