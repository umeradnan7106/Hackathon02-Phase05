# Kubernetes Secret Creation

**IMPORTANT**: Secrets MUST NOT be committed to Git. Create them via kubectl command only.

## Create Secret

Run this command to create the `app-secrets` Secret in the `todo-app` namespace:

```bash
kubectl create secret generic app-secrets \
  --from-literal=GEMINI_API_KEY=your-actual-gemini-api-key-here \
  --from-literal=BETTER_AUTH_SECRET=your-actual-better-auth-secret-min-32-chars \
  --from-literal=DATABASE_URL=postgresql://username:password@your-neon-host.neon.tech/dbname?sslmode=require \
  -n todo-app
```

## Verify Secret Created

```bash
kubectl get secret app-secrets -n todo-app
kubectl describe secret app-secrets -n todo-app
```

## Update Secret (if needed)

```bash
# Delete existing secret
kubectl delete secret app-secrets -n todo-app

# Recreate with new values
kubectl create secret generic app-secrets \
  --from-literal=OPENAI_API_KEY=sk-new-key \
  --from-literal=BETTER_AUTH_SECRET=new-secret \
  --from-literal=DATABASE_URL=postgresql://... \
  -n todo-app
```

## Security Notes

- Never commit secrets to Git
- Never include secrets in ConfigMap (use Secret only)
- Secrets are base64 encoded automatically by kubectl
- Pods can access secrets as environment variables
