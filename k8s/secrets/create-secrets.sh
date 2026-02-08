#!/bin/bash
# T174: Script to create Kubernetes secrets

# This script helps create secrets with proper base64 encoding
# Usage: ./create-secrets.sh

echo "Creating Kubernetes secrets..."

# Prompt for values
read -p "Enter DATABASE_URL: " DATABASE_URL
read -p "Enter GEMINI_API_KEY: " GEMINI_API_KEY
read -p "Enter BETTER_AUTH_SECRET: " BETTER_AUTH_SECRET

# Base64 encode
DATABASE_URL_B64=$(echo -n "$DATABASE_URL" | base64)
GEMINI_API_KEY_B64=$(echo -n "$GEMINI_API_KEY" | base64)
BETTER_AUTH_SECRET_B64=$(echo -n "$BETTER_AUTH_SECRET" | base64)

# Create secret YAML
cat > app-secrets.yaml << EOF
apiVersion: v1
kind: Secret
metadata:
  name: app-secrets
  namespace: todo-app
type: Opaque
data:
  DATABASE_URL: $DATABASE_URL_B64
  GEMINI_API_KEY: $GEMINI_API_KEY_B64
  BETTER_AUTH_SECRET: $BETTER_AUTH_SECRET_B64
EOF

echo "✅ Secret file created: app-secrets.yaml"
echo "Apply with: kubectl apply -f app-secrets.yaml"
