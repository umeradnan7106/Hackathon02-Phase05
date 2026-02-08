---
id: 011
title: API Connectivity Fix - Next.js Build-Time Environment Variables
stage: green
date: 2026-01-29
surface: agent
model: claude-sonnet-4-5
feature: 004-k8s-deployment
branch: 004-k8s-deployment
user: Dell
command: troubleshooting
labels: ["debugging", "troubleshooting", "docker", "nextjs", "kubernetes", "environment-variables", "green", "phase-iv"]
links:
  spec: specs/004-k8s-deployment/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - frontend/Dockerfile
 - k8s/backend-service.yaml
 - k8s/configmap.yaml
tests:
 - User tested signup functionality (working)
 - User tested login functionality (working)
 - User tested AI chat and task management (working)
 - Browser console verified no ERR_CONNECTION_REFUSED errors
---

## Prompt

**Initial Issue Report:**
"mene http://localhost:30000 search kia front page display horaha hai lekin jo functionalities isme lahi hui hain woh nhi chal rahi srif loading likha hua araha hai"

(Translation: "I searched http://localhost:30000, the front page is displaying but the functionalities are not working, it's just showing 'loading'")

**Error Details Provided:**
```
Failed to load resource: net::ERR_CONNECTION_REFUSED :8000/api/auth/login:1
Failed to load resource: net::ERR_CONNECTION_REFUSED :8000/api/auth/signup:1
```

User reported signup showing network error, console showing connection refused to port 8000.

**Follow-up Confirmation:**
"acha abhi sab sahi chal raha hai"

(Translation: "okay, now everything is working fine")

## Response snapshot

**Problem Diagnosed:**

Frontend was trying to connect to backend API on port 8000 instead of 31000 (the NodePort where backend was exposed). Root cause: Next.js `NEXT_PUBLIC_*` environment variables are embedded at **build time**, not runtime. The Docker image `todo-frontend:v1` was built with default/old API URL. Simply updating ConfigMap and restarting pods doesn't change the baked-in JavaScript bundle.

**Solution Applied:**

1. **Updated `frontend/Dockerfile`** - Added build argument support:
   ```dockerfile
   ARG NEXT_PUBLIC_API_URL
   ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}
   ```

2. **Rebuilt Frontend Image** with correct API URL:
   ```bash
   docker build --build-arg NEXT_PUBLIC_API_URL=http://localhost:31000 -t todo-frontend:v3 -f frontend/Dockerfile frontend
   ```

3. **Updated Kubernetes Deployment**:
   ```bash
   kubectl set image deployment/frontend-deployment frontend=todo-frontend:v3 -n todo-app
   ```

4. **Verified Deployment**:
   - Rolling update completed successfully
   - 2/2 frontend pods running with v3 image
   - Backend accessible at http://localhost:31000/health
   - Frontend accessible at http://localhost:30000 with correct API URL

**Key Learning:**

Next.js treats environment variables differently:
- `NEXT_PUBLIC_*` variables → Embedded in JavaScript bundle at build time (client-side)
- Regular env vars → Available at runtime (server-side only)

For client-side API calls, the correct API URL must be provided during Docker build, not just in ConfigMap/runtime environment.

## Outcome

- ✅ Impact: Fixed critical API connectivity issue preventing all frontend functionality (signup, login, AI chat, tasks). Application now fully functional with browser able to communicate with backend API.
- 🧪 Tests: User successfully tested signup, login, AI chat, and task management features - all working without ERR_CONNECTION_REFUSED errors
- 📁 Files: Modified 1 file (frontend/Dockerfile), previously modified 2 files (k8s/backend-service.yaml, k8s/configmap.yaml from earlier fix attempt)
- 🔁 Next prompts: Application is fully functional. Potential next steps: optimize Docker image sizes (<200MB frontend, <400MB backend), implement Horizontal Pod Autoscaler (HPA), or proceed to Phase V (production cloud deployment)
- 🧠 Reflection: Initial fix attempt (updating ConfigMap and restarting pods) was insufficient because Next.js NEXT_PUBLIC_* variables are build-time constants, not runtime environment variables. This is a common gotcha when containerizing Next.js applications. The proper solution required understanding Next.js build process and rebuilding the Docker image with correct build arguments. This demonstrates importance of understanding framework-specific behavior when containerizing applications.

## Evaluation notes (flywheel)

- Failure modes observed: Next.js NEXT_PUBLIC_* environment variables are build-time only (embedded in JavaScript bundle), ConfigMap/runtime env vars don't affect client-side code, backend service initially ClusterIP (not browser-accessible)
- Graders run and results (PASS/FAIL): PASS - User confirmed all functionality working (signup, login, AI chat, task management), no console errors, full end-to-end application functional
- Prompt variant (if applicable): Troubleshooting session after initial sp.implement completion
- Next experiment (smallest change to try): Document this Next.js build-time env var pattern in DEPLOYMENT.md for future reference, or proceed with image size optimization using distroless base images
