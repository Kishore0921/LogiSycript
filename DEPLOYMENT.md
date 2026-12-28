# Production Deployment Guide

## 1. Prerequisites

- Docker Engine & Docker Compose v2
- Domain name with TLS/HTTPS reverse proxy (Nginx, Caddy, or cloud load balancer)
- Managed or containerized PostgreSQL 16 & Redis 7

## 2. Environment Configuration

1. Copy `.env.example` to `.env`.
2. Set:
   - `ENVIRONMENT=production`
   - `DEBUG=false`
   - `ALLOW_MOCK_OAUTH=false`
   - `SECRET_KEY=<48+ char random secret>`
   - `FRONTEND_URL=https://your-domain.com`
   - `CORS_ORIGINS=https://your-domain.com`
   - At least one AI provider key (`OPENAI_API_KEY`, `NVIDIA_API_KEY`, `ANTHROPIC_API_KEY`, or `GEMINI_API_KEY`).

## 3. Deploy with Docker Compose

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml build
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## 4. Health & Monitoring

- Liveness: `GET /health`
- Database Readiness: `GET /ready`
- Logs: `docker compose logs -f backend frontend`

## 5. Database Backups

```bash
docker compose exec postgres pg_dump -U logisycript logisycript > backup_$(date +%F).sql
```
