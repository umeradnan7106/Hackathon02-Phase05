#!/bin/bash
# T180: Kubernetes Deployment Script
# Deploys all services to Kubernetes cluster

set -e

echo "========================================="
echo "  Todo App - Kubernetes Deployment"
echo "========================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if kubectl is installed
if ! command -v kubectl &> /dev/null; then
    echo -e "${RED}✗ kubectl is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ kubectl found${NC}"

# Check if Dapr is installed
if ! command -v dapr &> /dev/null; then
    echo -e "${YELLOW}⚠ Dapr CLI not found. Install with: curl -fsSL https://raw.githubusercontent.com/dapr/cli/master/install/install.sh | /bin/bash${NC}"
fi

# Step 1: Create namespace
echo ""
echo "Step 1: Creating namespace..."
kubectl apply -f k8s/namespace.yaml
echo -e "${GREEN}✓ Namespace created${NC}"

# Step 2: Install Dapr to cluster (if not already installed)
echo ""
echo "Step 2: Checking Dapr installation..."
if kubectl get namespace dapr-system &> /dev/null; then
    echo -e "${GREEN}✓ Dapr already installed${NC}"
else
    echo "Installing Dapr to Kubernetes cluster..."
    dapr init -k
    echo -e "${GREEN}✓ Dapr installed${NC}"
fi

# Step 3: Apply Dapr components
echo ""
echo "Step 3: Applying Dapr components..."
kubectl apply -f k8s/dapr-components/dapr-config-k8s.yaml
kubectl apply -f k8s/dapr-components/kafka-pubsub-k8s.yaml
kubectl apply -f k8s/dapr-components/statestore-k8s.yaml
echo -e "${GREEN}✓ Dapr components applied${NC}"

# Step 4: Create ConfigMaps
echo ""
echo "Step 4: Creating ConfigMaps..."
kubectl apply -f k8s/configmaps/app-config.yaml
echo -e "${GREEN}✓ ConfigMaps created${NC}"

# Step 5: Create Secrets
echo ""
echo "Step 5: Creating Secrets..."
if [ -f "k8s/secrets/app-secrets.yaml" ]; then
    kubectl apply -f k8s/secrets/app-secrets.yaml
    echo -e "${GREEN}✓ Secrets created${NC}"
else
    echo -e "${YELLOW}⚠ No secrets file found. Create with: cd k8s/secrets && ./create-secrets.sh${NC}"
fi

# Step 6: Deploy infrastructure (Redpanda, Redis)
echo ""
echo "Step 6: Deploying infrastructure..."
kubectl apply -f k8s/deployments/redpanda-deployment.yaml
kubectl apply -f k8s/deployments/redis-deployment.yaml
echo "Waiting for infrastructure to be ready..."
sleep 10
echo -e "${GREEN}✓ Infrastructure deployed${NC}"

# Step 7: Deploy backend
echo ""
echo "Step 7: Deploying backend service..."
kubectl apply -f k8s/deployments/backend-deployment.yaml
echo -e "${GREEN}✓ Backend deployed${NC}"

# Step 8: Deploy microservices
echo ""
echo "Step 8: Deploying microservices..."
kubectl apply -f k8s/deployments/notification-service-deployment.yaml
kubectl apply -f k8s/deployments/recurring-service-deployment.yaml
kubectl apply -f k8s/deployments/audit-service-deployment.yaml
echo -e "${GREEN}✓ Microservices deployed${NC}"

# Step 9: Apply HPA (Horizontal Pod Autoscaler)
echo ""
echo "Step 9: Applying Horizontal Pod Autoscalers..."
kubectl apply -f k8s/hpa.yaml
echo -e "${GREEN}✓ HPAs applied${NC}"

# Step 10: Apply Ingress
echo ""
echo "Step 10: Applying Ingress..."
if kubectl apply -f k8s/ingress.yaml 2>/dev/null; then
    echo -e "${GREEN}✓ Ingress applied${NC}"
else
    echo -e "${YELLOW}⚠ Ingress controller may not be installed${NC}"
fi

# Display deployment status
echo ""
echo "========================================="
echo "  Deployment Complete!"
echo "========================================="
echo ""
echo "Checking pod status..."
kubectl get pods -n todo-app

echo ""
echo "Checking services..."
kubectl get svc -n todo-app

echo ""
echo -e "${GREEN}Deployment successful!${NC}"
echo ""
echo "Next steps:"
echo "1. Check pod logs: kubectl logs -n todo-app <pod-name>"
echo "2. Port forward for testing: kubectl port-forward -n todo-app svc/backend-service 8000:8000"
echo "3. Access services via Ingress: https://todo-app.example.com"
echo ""
