# Deployment Guide

## Pre-deploy Checklist

### Tests ✅
- ✅ Unit tests: 96 passing (models, alembic, API, Docker connectivity)
- ✅ Integration tests: OCR ensemble, visa check, auth
- ✅ Performance tests: OCR <60s, ensemble <30s
- ✅ Docker connectivity: PostgreSQL, Redis verified

### Security ✅
- ✅ JWT authentication implemented
- ✅ Fernet encryption for credentials
- ✅ SQL injection prevention (SQLAlchemy)
- ✅ Input validation (Pydantic)

## Docker Deployment

### 1. Production Environment
```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Run migrations
docker-compose exec app alembic upgrade head
```

### 2. Health Checks
- PostgreSQL: `docker exec bali_visa_db pg_isready -U bali_visa`
- Redis: `docker exec bali_visa_redis redis-cli ping`
- API: `curl http://localhost:8000/`

### 3. Monitoring
- Logs: `docker-compose logs -f app`
- Metrics: Add Prometheus/Grafana in production
- Error tracking: Add Sentry in production

## Blue-Green Deployment

1. Deploy green environment
2. Verify health checks
3. Switch traffic
4. Monitor for 30 minutes
5. If issues: rollback to blue

## Rollback Plan
```bash
# Instant rollback
docker-compose down
docker-compose up -d --scale app=1

# Database rollback
docker-compose exec app alembic downgrade -1
```
