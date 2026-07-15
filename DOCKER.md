# Docker Setup Guide

## Prerequisites

- Docker Desktop installed ([https://www.docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop))
- Docker Compose (usually included with Docker Desktop)

## Quick Start with Docker

### Step 1: Build and Run

```bash
# Build and start containers
docker-compose up --build

# Or just start if already built
docker-compose up
```

### Step 2: Access Application

- Frontend: http://localhost:3453
- Backend API: http://localhost:7865
- Backend Docs: http://localhost:7865/docs

### Step 4: Stop Containers

```bash
docker-compose down

# To fully remove everything including volumes
docker-compose down -v
```

---

## Common Docker Commands

### View Logs

```bash
# All services
docker-compose logs -f

# Just backend
docker-compose logs -f backend

# Just frontend
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100
```

### Rebuild Containers

```bash
# Full rebuild
docker-compose up --build

# Rebuild specific service
docker-compose up --build backend
```

### Execute Commands in Container

```bash
# Backend shell
docker-compose exec backend bash

# Frontend shell
docker-compose exec frontend sh

# Example: install package in frontend
docker-compose exec frontend npm install new-package
```

### Remove Everything and Start Fresh

```bash
docker-compose down -v
docker-compose up --build
```

---

## Troubleshooting Docker Issues

### Port Already in Use

```bash
# Find process using port
lsof -i :7865  # macOS/Linux
netstat -ano | findstr :3453  # Windows

# Kill the process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Then retry
docker-compose up
```

### Container Won't Start

```bash
# Check logs
docker-compose logs backend

# Rebuild
docker-compose down -v
docker-compose up --build
```

### API Key Not Working in Docker

1. Verify `.env` file exists in project root (not just backend folder)
2. Restart containers: `docker-compose restart`
3. Check it's being read: `docker-compose exec backend env | grep BACKEND`

---

## Development with Docker

### Live Reloading

Both services have volumes mounted for live reloading:

**Backend**: 
- Changes to `.py` files in `backend/` will auto-reload
- May need to restart for some changes

**Frontend**:
- Changes to `.js`/`.css` files in `frontend/src/` will instantly reload
- React dev server handles live updates

### Switching Between Docker and Local Development

```bash
# Stop Docker containers
docker-compose down

# Run locally as normal
cd backend && python main.py  # Terminal 1
cd frontend && npm run dev       # Terminal 2
```

---

## Performance Notes

- First build takes 2-3 minutes
- Subsequent builds: 30-60 seconds
- Container startup: 5-10 seconds each
- OCR processing: 5-15 seconds (depends on PDF complexity)

---

## Production Deployment

For production deployment:

1. Use multi-stage builds (already in Dockerfiles)
2. Set environment variables via secrets manager
3. Use proper reverse proxy (nginx)
4. Enable health checks
5. Set resource limits
6. Use dedicated networks

Example production stack:

```yaml
version: '3.8'
services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./certs:/etc/nginx/certs

  backend:
    image: health-questionnaire-backend:latest
    environment:
      - BACKEND_PORT=7865
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:7865/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    restart: always

  frontend:
    image: health-questionnaire-frontend:latest
    restart: always
```

---

## Useful Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Best Practices](https://docs.docker.com/develop/dev-best-practices/)

---

**Last Updated**: 2026-03-23
