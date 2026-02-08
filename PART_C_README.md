# Phase V - Part C: Kubernetes Deployment Guide

**Date:** 2026-02-06
**Status:** ✅ Manifests Ready | Deployment Pending
**Target:** Production Kubernetes Cluster

---

## 🎯 What's in Part C

Part C deploys the entire event-driven architecture to Kubernetes:

- ✅ All service deployments with Dapr sidecars
- ✅ Horizontal Pod Autoscaling (HPA)
- ✅ ConfigMaps & Secrets management
- ✅ Ingress for HTTP routing
- ✅ Resource limits & health checks
- ✅ Production-ready configuration

---

## 📦 What We Created

### Kubernetes Manifests

```
k8s/
├── namespace.yaml                      # Todo-app namespace
├── configmaps/
│   └── app-config.yaml                # Application configuration
├── secrets/
│   ├── create-secrets.sh              # Helper script
│   └── app-secrets.yaml               # Secrets (gitignored)
├── deployments/
│   ├── redpanda-deployment.yaml       # Kafka broker
│   ├── redis-deployment.yaml          # State store
│   ├── backend-deployment.yaml        # Backend API
│   ├── notification-service-deployment.yaml
│   ├── recurring-service-deployment.yaml
│   └── audit-service-deployment.yaml
├── dapr-components/
│   ├── dapr-config-k8s.yaml          # Dapr configuration
│   ├── kafka-pubsub-k8s.yaml         # Kafka pub/sub
│   └── statestore-k8s.yaml           # Redis state store
├── hpa.yaml                           # Horizontal Pod Autoscalers
└── ingress.yaml                       # HTTP routing

deploy-k8s.sh                          # Deployment script
```

---

## 🚀 Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Kubernetes Cluster                        │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Namespace: todo-app                    │    │
│  │                                                     │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │         Ingress (NGINX)                      │ │    │
│  │  │  - todo-app.example.com → Frontend          │ │    │
│  │  │  - api.todo-app.example.com → Backend      │ │    │
│  │  └──────────────┬───────────────────────────────┘ │    │
│  │                 │                                  │    │
│  │  ┌──────────────┴──────────────────────────────┐ │    │
│  │  │         Backend Service (Replicas: 2-10)   │ │    │
│  │  │  - Pod 1 + Dapr Sidecar                    │ │    │
│  │  │  - Pod 2 + Dapr Sidecar                    │ │    │
│  │  │  - Auto-scaling: CPU 70%, Memory 80%       │ │    │
│  │  └──────────────┬───────────────────────────────┘ │    │
│  │                 │                                  │    │
│  │  ┌──────────────┴──────────────────────────────┐ │    │
│  │  │   Redpanda (Kafka) + Redis                 │ │    │
│  │  │  - Topic: task-events                      │ │    │
│  │  │  - State store for Dapr                    │ │    │
│  │  └──────────────┬───────────────────────────────┘ │    │
│  │                 │                                  │    │
│  │  ┌──────────────┴──────────────────────────────┐ │    │
│  │  │         3 Microservices (Replicas: 2-5)    │ │    │
│  │  │  - Notification Service + Dapr             │ │    │
│  │  │  - Recurring Service + Dapr                │ │    │
│  │  │  - Audit Service + Dapr                    │ │    │
│  │  │  - Auto-scaling: CPU 70%                   │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  │                                                     │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │        Dapr Control Plane (dapr-system)            │    │
│  │  - dapr-operator                                   │    │
│  │  - dapr-sidecar-injector                          │    │
│  │  - dapr-placement                                  │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

---

## 📋 Prerequisites

### 1. Kubernetes Cluster
Choose one of:
- **Local**: Minikube, Kind, Docker Desktop
- **Cloud**: GKE, EKS, AKS, DigitalOcean Kubernetes

### 2. Required Tools
```bash
# kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"

# Dapr CLI
curl -fsSL https://raw.githubusercontent.com/dapr/cli/master/install/install.sh | /bin/bash

# Helm (optional)
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
```

### 3. Docker Images
Build all images:
```bash
# Backend
cd backend && docker build -t todo-backend:v1 .

# Microservices
cd notification-service && docker build -t notification-service:v1 .
cd recurring-service && docker build -t recurring-service:v1 .
cd audit-service && docker build -t audit-service:v1 .
```

If using cloud registry (e.g., Docker Hub, GCR):
```bash
docker tag todo-backend:v1 yourregistry/todo-backend:v1
docker push yourregistry/todo-backend:v1
# Repeat for all services
```

---

## 🚀 Deployment Steps

### Option 1: Automated Deployment

```bash
# 1. Create secrets first
cd k8s/secrets
chmod +x create-secrets.sh
./create-secrets.sh

# 2. Run deployment script
cd ../..
chmod +x deploy-k8s.sh
./deploy-k8s.sh
```

### Option 2: Manual Deployment

```bash
# 1. Create namespace
kubectl apply -f k8s/namespace.yaml

# 2. Install Dapr
dapr init -k

# 3. Apply Dapr components
kubectl apply -f k8s/dapr-components/

# 4. Create ConfigMaps
kubectl apply -f k8s/configmaps/

# 5. Create Secrets
kubectl apply -f k8s/secrets/app-secrets.yaml

# 6. Deploy infrastructure
kubectl apply -f k8s/deployments/redpanda-deployment.yaml
kubectl apply -f k8s/deployments/redis-deployment.yaml

# Wait for infrastructure
kubectl wait --for=condition=ready pod -l app=redpanda -n todo-app --timeout=300s
kubectl wait --for=condition=ready pod -l app=redis -n todo-app --timeout=300s

# 7. Deploy backend
kubectl apply -f k8s/deployments/backend-deployment.yaml

# 8. Deploy microservices
kubectl apply -f k8s/deployments/notification-service-deployment.yaml
kubectl apply -f k8s/deployments/recurring-service-deployment.yaml
kubectl apply -f k8s/deployments/audit-service-deployment.yaml

# 9. Apply HPA
kubectl apply -f k8s/hpa.yaml

# 10. Apply Ingress
kubectl apply -f k8s/ingress.yaml
```

---

## ✅ Verification

### Check Pod Status
```bash
kubectl get pods -n todo-app

# Expected output:
# NAME                                  READY   STATUS    RESTARTS
# backend-xxx                           2/2     Running   0
# notification-service-xxx              2/2     Running   0
# recurring-service-xxx                 2/2     Running   0
# audit-service-xxx                     2/2     Running   0
# redpanda-xxx                          1/1     Running   0
# redis-xxx                             1/1     Running   0
```

### Check Services
```bash
kubectl get svc -n todo-app

# Expected services:
# backend-service           ClusterIP   <IP>   8000/TCP
# notification-service      ClusterIP   <IP>   8001/TCP
# recurring-service         ClusterIP   <IP>   8002/TCP
# audit-service             ClusterIP   <IP>   8003/TCP
# redpanda-service          ClusterIP   <IP>   9092/TCP
# redis-service             ClusterIP   <IP>   6379/TCP
```

### Check Dapr Components
```bash
kubectl get components -n todo-app

# Expected:
# kafka-pubsub
# statestore
# dapr-config
```

### Test Services
```bash
# Port forward backend
kubectl port-forward -n todo-app svc/backend-service 8000:8000

# Test health
curl http://localhost:8000/health

# Port forward notification service
kubectl port-forward -n todo-app svc/notification-service 8001:8001
curl http://localhost:8001/health
```

---

## 📊 Resource Allocation

### Backend
- **Requests**: 512Mi RAM, 500m CPU
- **Limits**: 1Gi RAM, 1000m CPU
- **Replicas**: 2-10 (auto-scaling)

### Microservices (Each)
- **Requests**: 256Mi RAM, 250m CPU
- **Limits**: 512Mi RAM, 500m CPU
- **Replicas**: 2-5 (auto-scaling)

### Infrastructure
**Redpanda:**
- **Requests**: 512Mi RAM, 500m CPU
- **Limits**: 1Gi RAM, 1000m CPU

**Redis:**
- **Requests**: 256Mi RAM, 250m CPU
- **Limits**: 512Mi RAM, 500m CPU

**Total Minimum**: ~3.5 GB RAM, ~3.5 CPU cores

---

## 🔧 Configuration

### Environment Variables (ConfigMap)
- `KAFKA_BROKER`: Redpanda service address
- `REDIS_URL`: Redis connection string
- `CORS_ORIGINS`: Allowed origins
- Service URLs for inter-service communication

### Secrets
- `DATABASE_URL`: PostgreSQL connection string
- `GEMINI_API_KEY`: Google Gemini API key
- `BETTER_AUTH_SECRET`: Authentication secret

### Dapr Settings
- **App ID**: Unique per service
- **App Port**: Service HTTP port
- **Config**: dapr-config
- **Log Level**: info

---

## 🌐 Ingress Configuration

### DNS Setup (Required)
Point your domain to the Kubernetes cluster's ingress IP:

```bash
# Get ingress IP
kubectl get ingress -n todo-app

# Add DNS A records:
# todo-app.example.com → INGRESS_IP
# api.todo-app.example.com → INGRESS_IP
```

### TLS/SSL
Install cert-manager for automatic SSL:
```bash
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml
```

---

## 📈 Monitoring & Logs

### View Logs
```bash
# Backend logs
kubectl logs -n todo-app -l app=backend -f

# Microservice logs
kubectl logs -n todo-app -l app=notification-service -f
kubectl logs -n todo-app -l app=recurring-service -f
kubectl logs -n todo-app -l app=audit-service -f

# Dapr sidecar logs
kubectl logs -n todo-app <pod-name> -c daprd
```

### Metrics
```bash
# Pod resource usage
kubectl top pods -n todo-app

# HPA status
kubectl get hpa -n todo-app
```

---

## 🐛 Troubleshooting

### Pods Not Starting
```bash
# Describe pod
kubectl describe pod <pod-name> -n todo-app

# Check events
kubectl get events -n todo-app --sort-by='.lastTimestamp'
```

### Dapr Issues
```bash
# Check Dapr status
dapr status -k

# Check Dapr components
kubectl get components -n todo-app
```

### Service Communication Issues
```bash
# Test DNS resolution
kubectl run -it --rm debug --image=busybox --restart=Never -n todo-app -- nslookup backend-service

# Test service connectivity
kubectl run -it --rm debug --image=curlimages/curl --restart=Never -n todo-app -- curl http://backend-service:8000/health
```

---

## 🚀 Production Checklist

- [ ] Docker images pushed to container registry
- [ ] Secrets created with production values
- [ ] DNS records configured
- [ ] SSL certificates installed
- [ ] Resource limits appropriate for load
- [ ] HPA configured with correct thresholds
- [ ] Monitoring and logging setup
- [ ] Backup strategy for stateful services
- [ ] Ingress controller installed
- [ ] Network policies configured (optional)

---

## 📊 Deployment Summary

| Component | Replicas | Auto-scale | Resources |
|-----------|----------|------------|-----------|
| Backend | 2 | 2-10 | 512Mi-1Gi, 500m-1000m |
| Notification | 2 | 2-5 | 256Mi-512Mi, 250m-500m |
| Recurring | 2 | 2-5 | 256Mi-512Mi, 250m-500m |
| Audit | 2 | 2-5 | 256Mi-512Mi, 250m-500m |
| Redpanda | 1 | No | 512Mi-1Gi, 500m-1000m |
| Redis | 1 | No | 256Mi-512Mi, 250m-500m |

**Total Pods (Min):** 9 pods (7 app + 7 Dapr sidecars = 14 containers)
**Total Pods (Max):** 23 pods (with auto-scaling)

---

## ✅ Success Criteria

- [ ] All pods in `Running` state
- [ ] All services accessible via ClusterIP
- [ ] Health checks passing
- [ ] Dapr sidecars injected
- [ ] Kafka topic created and accessible
- [ ] Redis connection working
- [ ] Auto-scaling triggers working
- [ ] Ingress routing correctly
- [ ] No error logs in pods

---

## 🎉 Next Steps

After successful deployment:

1. **Testing**: Run end-to-end tests
2. **Monitoring**: Setup Prometheus + Grafana
3. **Logging**: Setup ELK/Loki stack
4. **CI/CD**: Automate deployments with GitHub Actions
5. **Security**: Implement network policies and RBAC
6. **Scaling**: Load test and tune HPA settings

---

**Part C Kubernetes Manifests: Complete!** ✅

Ready to deploy to any Kubernetes cluster! 🚀
