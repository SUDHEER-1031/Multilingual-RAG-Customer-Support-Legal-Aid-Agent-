# AWS Deployment Guide – NyayaMitra AI

NyayaMitra AI is architected for clean containerized deployment on AWS using managed storage, relational, and vector infrastructure.

## 1. Recommended AWS Production Topology

- **Compute**: Amazon ECS (Fargate) or EC2 running the `backend` (`Dockerfile` in `backend/`) and `frontend` (`Dockerfile` in `frontend/`).
- **Load Balancing & TLS**: AWS Application Load Balancer (ALB) with ACM TLS certificate (`https://`), routing `/api/*` to the FastAPI ECS service (port `8000`) and `/*` to the Next.js ECS service (port `3000`).
- **Database**: Amazon RDS for PostgreSQL 16 (`DATABASE_URL=postgresql+psycopg://...`).
- **Vector Store**: Qdrant Cloud (or dedicated Qdrant container on ECS with EFS persistent storage) configured via `QDRANT_URL` and `QDRANT_API_KEY`.
- **PDF Object Storage**: Amazon S3 (`STORAGE_BACKEND=s3`, `AWS_S3_BUCKET`, `AWS_REGION`) using IAM Task Roles (no static AWS access keys in `.env`).
- **Secrets Management**: AWS Secrets Manager / SSM Parameter Store injecting `OPENAI_API_KEY`, `SECRET_KEY`, `DATABASE_URL`, and `QDRANT_API_KEY` into ECS task definitions.

## 2. Pre-Deployment Checklist

1. Generate a strong `SECRET_KEY`:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
2. Set `CORS_ORIGINS` strictly to your HTTPS frontend domain (e.g., `https://nyayamitra.yourdomain.in`).
3. Set `NEXT_PUBLIC_API_BASE_URL` at frontend Docker build time to your public API endpoint (`https://api.nyayamitra.yourdomain.in/api/v1` or ALB path `https://nyayamitra.yourdomain.in/api/v1`).
4. Run database migrations via Alembic on deploy (the backend `Dockerfile` runs `alembic upgrade head` automatically before starting Uvicorn).
5. Provision the first admin account securely using `python -m app.db.seed --email ... --password ...` inside a one-off ECS task, then keep `SEED_DEFAULT_ADMIN=false`.

## 3. Health Checks

- Backend ALB health check path: `/api/v1/health` (verifies database connectivity and reports service readiness).
- Frontend ALB health check path: `/` (HTTP `200`).
