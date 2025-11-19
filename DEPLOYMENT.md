# BBPS Microservice - Production Deployment Guide

## 🎯 Overview

This guide covers deploying the BBPS Payment Gateway microservice using Docker with:
- **PostgreSQL** database
- **Redis** for caching
- **Nginx** as reverse proxy
- **Complete security** features
- **Production-grade logging** and monitoring

## 📋 Prerequisites

- Docker 20.10+ and Docker Compose 2.0+
- 2GB+ RAM
- 10GB+ disk space
- SSL certificates (for production)

## 🚀 Quick Start

### 1. Clone and Configure

```bash
# Navigate to project
cd BBPSmicroService

# Create environment file from template
cp .env.production .env

# Edit .env with your actual credentials
nano .env
```

### 2. Update Environment Variables

**Critical variables to change:**

```env
# Database
DB_PASSWORD=YOUR_STRONG_DATABASE_PASSWORD_HERE

# Redis
REDIS_PASSWORD=YOUR_STRONG_REDIS_PASSWORD_HERE

# JWT Secret (generate with: openssl rand -hex 32)
SECRET_KEY=YOUR_32_CHAR_OR_LONGER_SECRET_KEY_HERE

# BBPS API
BBPS_BASE_URL=https://your-bbps-api-url.com
ACCESS_CODE=YOUR_BBPS_ACCESS_CODE
INSTITUTE_ID=YOUR_INSTITUTE_ID
CCA_ENCRYPTION_KEY=YOUR_ENCRYPTION_KEY

# CORS (your frontend domains)
CORS_ORIGINS=https://yourdomain.com,https://admin.yourdomain.com
```

### 3. SSL Certificates

For production, place SSL certificates in `ssl/` directory:

```bash
mkdir -p ssl
# Copy your SSL certificate and key
cp /path/to/cert.pem ssl/cert.pem
cp /path/to/key.pem ssl/key.pem
```

Or generate self-signed (development only):

```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/key.pem -out ssl/cert.pem
```

### 4. Deploy

**Development:**

```bash
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

**Production:**

```bash
docker-compose up -d
```

## 📁 Project Structure

```
BBPSmicroService/
├── Dockerfile                  # Application container
├── docker-compose.yml          # Production stack
├── docker-compose.dev.yml      # Development overrides
├── nginx.conf                  # Nginx reverse proxy config
├── init-db.sql                # PostgreSQL initialization
├── logging_config.json         # Logging configuration
├── .env                       # Environment variables (create this)
├── .env.production            # Production template
└── app/
    ├── main_production.py     # Production entry point (USE THIS)
    ├── core/
    │   ├── security.py        # JWT authentication
    │   ├── cache.py          # Redis caching
    │   ├── database_postgres.py  # PostgreSQL config
    ├── middleware/
    │   ├── rate_limiter.py   # Rate limiting
    │   ├── security_headers.py  # Security headers
    ├── routers/
    │   └── monitoring.py     # Health checks & metrics
    └── ...
```

## 🐳 Docker Services

### Stack Overview

| Service | Container | Port | Purpose |
|---------|-----------|------|---------|
| **app** | bbps_app | 8000 | FastAPI application |
| **postgres** | bbps_postgres | 5432 | PostgreSQL database |
| **redis** | bbps_redis | 6379 | Cache & rate limiting |
| **nginx** | bbps_nginx | 80, 443 | Reverse proxy & SSL |

### Service Details

#### Application (app)
- **Image**: Custom (built from Dockerfile)
- **Replicas**: 1 (use orchestrator like Kubernetes for scaling)
- **Health Check**: HTTP GET /health every 30s
- **Volumes**:
  - `./logs:/app/logs` - Application logs
  - `./uploads:/app/uploads` - File uploads

#### PostgreSQL (postgres)
- **Image**: postgres:15-alpine
- **Data**: Persistent volume `bbps_postgres_data`
- **Initialization**: `init-db.sql` on first run
- **Health Check**: `pg_isready` every 10s

#### Redis (redis)
- **Image**: redis:7-alpine
- **Data**: Persistent volume `bbps_redis_data`
- **Mode**: Append-only file (AOF) for durability
- **Health Check**: Redis PING every 10s

#### Nginx (nginx)
- **Image**: nginx:alpine
- **Config**: Custom security-hardened configuration
- **SSL**: Terminates HTTPS
- **Features**:
  - Rate limiting (10 req/s per IP)
  - Security headers
  - Gzip compression
  - Health check proxying

## 🔧 Configuration

### Environment Variables Reference

#### Application

```env
APP_NAME=BBPS Payment Gateway API
DEBUG=False  # MUST be False in production
HOST=0.0.0.0
PORT=8000
```

#### Database (PostgreSQL)

```env
DB_DRIVER=postgresql+asyncpg
DB_HOST=postgres
DB_PORT=5432
DB_NAME=bbpsdb
DB_USERNAME=bbpsuser
DB_PASSWORD=<strong-password>
```

#### Redis

```env
REDIS_URL=redis://:${REDIS_PASSWORD}@redis:6379/0
REDIS_PASSWORD=<strong-password>
```

#### Security

```env
SECRET_KEY=<32+ character secret>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com
```

#### CORS

```env
CORS_ORIGINS=https://yourdomain.com
CORS_ALLOW_CREDENTIALS=true
CORS_ALLOW_METHODS=GET,POST,PUT,DELETE,OPTIONS
```

#### Logging

```env
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
LOG_FILE=logs/app.log
```

## 🏃 Running the Application

### Start All Services

```bash
docker-compose up -d
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f app
docker-compose logs -f postgres
docker-compose logs -f redis
docker-compose logs -f nginx
```

### Stop Services

```bash
docker-compose down
```

### Stop and Remove Volumes (⚠️ Data Loss)

```bash
docker-compose down -v
```

### Restart Services

```bash
docker-compose restart
docker-compose restart app  # Restart specific service
```

## 🔍 Health Checks & Monitoring

### Health Check Endpoints

```bash
# Basic health (via nginx)
curl https://yourdomain.com/health

# Detailed health
curl https://yourdomain.com/api/v1/monitoring/health/detailed

# Readiness (Kubernetes)
curl https://yourdomain.com/api/v1/monitoring/health/ready

# Liveness (Kubernetes)
curl https://yourdomain.com/api/v1/monitoring/health/live
```

### Prometheus Metrics

```bash
curl https://yourdomain.com/api/v1/monitoring/metrics
```

### System Stats

```bash
# System resources
curl https://yourdomain.com/api/v1/monitoring/stats/system

# Application stats
curl https://yourdomain.com/api/v1/monitoring/stats/application

# Cache stats
curl https://yourdomain.com/api/v1/monitoring/stats/cache
```

## 📊 Monitoring Setup

### Accessing Services (Development)

- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Metrics**: http://localhost:8000/api/v1/monitoring/metrics
- **PgAdmin**: http://localhost:5050 (dev only)
- **Redis Commander**: http://localhost:8081 (dev only)

### Log Files

Logs are stored in `./logs/` directory:

```
logs/
├── app.log        # Main application log
├── error.log      # Errors only
└── app.json       # JSON formatted (for log aggregators)
```

### Log Rotation

- **Max Size**: 10MB per file
- **Backups**: 5 files kept
- **Format**: Timestamped with rotation

## 🔐 Security Features

### Implemented Security

✅ **Authentication**
- JWT token-based authentication
- Configurable token expiration
- Secure password hashing (bcrypt)

✅ **Authorization**
- Role-based access control (RBAC) support
- API key authentication for services

✅ **Rate Limiting**
- Redis-backed rate limiting
- Per-IP and per-user limits
- Configurable thresholds

✅ **Security Headers**
- X-Frame-Options: DENY
- X-Content-Type-Options: nosniff
- X-XSS-Protection
- Content-Security-Policy
- Strict-Transport-Security (HSTS)

✅ **SSL/TLS**
- HTTPS enforcement
- TLS 1.2+ only
- Strong cipher suites

✅ **Network Security**
- Non-root container user
- Internal Docker network
- Nginx reverse proxy
- CORS protection

✅ **Input Validation**
- Request size limits
- Pydantic schema validation
- SQL injection prevention (SQLAlchemy ORM)

### Security Checklist

Before production:

- [ ] Change all default passwords
- [ ] Generate strong SECRET_KEY (32+ chars)
- [ ] Configure valid SSL certificates
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Update CORS_ORIGINS to your domains only
- [ ] Enable firewall rules
- [ ] Set up regular database backups
- [ ] Configure log aggregation
- [ ] Set up monitoring alerts
- [ ] Review and harden nginx.conf
- [ ] Implement API authentication on all endpoints

## 🔄 Database Management

### Initial Setup

Database tables are created automatically on first run. For production, use migrations:

```bash
# Install Alembic
pip install alembic

# Initialize migrations
alembic init migrations

# Create migration
alembic revision --autogenerate -m "Initial migration"

# Apply migration
docker-compose exec app alembic upgrade head
```

### Database Access

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U bbpsuser -d bbpsdb

# Backup database
docker-compose exec postgres pg_dump -U bbpsuser bbpsdb > backup.sql

# Restore database
docker-compose exec -T postgres psql -U bbpsuser -d bbpsdb < backup.sql
```

### Redis CLI

```bash
# Connect to Redis
docker-compose exec redis redis-cli -a ${REDIS_PASSWORD}

# View cache keys
docker-compose exec redis redis-cli -a ${REDIS_PASSWORD} KEYS "*"

# Clear all cache
docker-compose exec redis redis-cli -a ${REDIS_PASSWORD} FLUSHDB
```

## 🎯 Performance Tuning

### Application Workers

Adjust in `Dockerfile` CMD or docker-compose override:

```yaml
command: uvicorn app.main_production:app --host 0.0.0.0 --port 8000 --workers 8
```

**Formula**: `workers = (2 x CPU_cores) + 1`

### Database Connection Pool

Edit `app/core/database_postgres.py`:

```python
engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_size=20,        # Adjust based on load
    max_overflow=40,     # Adjust based on load
    pool_recycle=3600,
)
```

### Redis Configuration

For high-traffic scenarios, increase Redis max memory:

```yaml
redis:
  command: redis-server --maxmemory 512mb --maxmemory-policy allkeys-lru
```

## 🐛 Troubleshooting

### Application Won't Start

```bash
# Check logs
docker-compose logs app

# Common issues:
# 1. Database not ready
# 2. Missing environment variables
# 3. Port already in use
```

### Database Connection Error

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Test connection
docker-compose exec postgres pg_isready -U bbpsuser

# Check credentials in .env
```

### Redis Connection Error

```bash
# Check Redis is running
docker-compose ps redis

# Test connection
docker-compose exec redis redis-cli -a ${REDIS_PASSWORD} PING
```

### High Memory Usage

```bash
# Check container stats
docker stats

# View PostgreSQL connections
docker-compose exec postgres psql -U bbpsuser -d bbpsdb -c "SELECT count(*) FROM pg_stat_activity;"
```

### SSL Certificate Issues

```bash
# Verify certificate
openssl x509 -in ssl/cert.pem -text -noout

# Test SSL connection
curl -vI https://yourdomain.com
```

## 📈 Scaling

### Horizontal Scaling (Multiple Instances)

Use Docker Swarm or Kubernetes:

**Docker Swarm:**
```bash
docker swarm init
docker stack deploy -c docker-compose.yml bbps
docker service scale bbps_app=5
```

**Kubernetes:**
- Use provided k8s manifests (create separate)
- Configure HPA (Horizontal Pod Autoscaler)
- Use managed PostgreSQL (AWS RDS, Google Cloud SQL)
- Use managed Redis (AWS ElastiCache, Redis Cloud)

### Load Balancing

nginx configuration supports multiple upstream servers:

```nginx
upstream bbps_app {
    least_conn;
    server app1:8000 max_fails=3 fail_timeout=30s;
    server app2:8000 max_fails=3 fail_timeout=30s;
    server app3:8000 max_fails=3 fail_timeout=30s;
}
```

## 🔄 Updates & Maintenance

### Update Application

```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose build app
docker-compose up -d app
```

### Database Migrations

```bash
# Create migration
docker-compose exec app alembic revision --autogenerate -m "Description"

# Apply migration
docker-compose exec app alembic upgrade head
```

### Backup Strategy

```bash
#!/bin/bash
# backup.sh - Run daily via cron

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=./backups/$DATE

mkdir -p $BACKUP_DIR

# Backup database
docker-compose exec postgres pg_dump -U bbpsuser bbpsdb > $BACKUP_DIR/db.sql

# Backup Redis
docker-compose exec redis redis-cli -a ${REDIS_PASSWORD} --rdb $BACKUP_DIR/redis.rdb

# Backup uploads
cp -r ./uploads $BACKUP_DIR/

# Compress
tar -czf backups/backup_$DATE.tar.gz $BACKUP_DIR
rm -rf $BACKUP_DIR
```

## 📞 Support & Monitoring

### Recommended Monitoring Tools

- **Prometheus** + **Grafana**: Metrics visualization
- **ELK Stack**: Log aggregation
- **Sentry**: Error tracking
- **Datadog**: All-in-one monitoring
- **New Relic**: APM

### Alert Configuration

Set up alerts for:
- Service downtime
- High error rates
- Database connection failures
- High memory/CPU usage
- SSL certificate expiration
- Disk space running low

---

## 🎉 Deployment Complete!

Your BBPS microservice is now running with:
- ✅ PostgreSQL database
- ✅ Redis caching
- ✅ JWT authentication
- ✅ Rate limiting
- ✅ SSL/TLS encryption
- ✅ Comprehensive logging
- ✅ Health checks & monitoring
- ✅ Production-grade security

**Access Your API**: https://yourdomain.com/docs (if DEBUG=True)

**Health Check**: https://yourdomain.com/health

**Metrics**: https://yourdomain.com/api/v1/monitoring/metrics

For issues, check logs: `docker-compose logs -f app`
