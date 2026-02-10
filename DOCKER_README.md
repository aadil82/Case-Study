# Dockerized Express.js Application

## Overview
This directory contains a containerized Express.js application with Docker and Docker Compose configurations.

## Files
- `Dockerfile` - Multi-stage Docker image configuration
- `docker-compose.yml` - Docker Compose orchestration file
- `.dockerignore` - Excludes unnecessary files from the image

## Prerequisites
- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)

## Quick Start

### Build and Run with Docker Compose
```bash
# Start the application
docker-compose up -d

# View logs
docker-compose logs -f express-app

# Stop the application
docker-compose down
```

The application will be accessible at: **http://localhost:4567**

### Build and Run with Docker Only
```bash
# Build the image
docker build -t express-app:latest .

# Run the container
docker run -d \
  --name express-app \
  -p 4567:3000 \
  express-app:latest

# View logs
docker logs -f express-app

# Stop and remove
docker stop express-app
docker rm express-app
```

## Configuration

### Port Mapping
- **Host Port**: 4567 (as required)
- **Container Port**: 3000 (Express default)
- Mapping: `4567:3000` in docker-compose.yml

### Environment Variables
You can customize environment variables in `docker-compose.yml`:
```yaml
environment:
  - NODE_ENV=production
  - PORT=3000
```

## Health Check
The container includes a health check that:
- Runs every 30 seconds
- Checks if the app responds on `/health` endpoint
- Marks container as unhealthy after 3 failed attempts

Check health status:
```bash
docker inspect --format='{{.State.Health.Status}}' express-app
```

## Development

### Rebuild After Code Changes
```bash
docker-compose up -d --build
```

### View Container Logs
```bash
# All logs
docker-compose logs express-app

# Follow logs (real-time)
docker-compose logs -f express-app

# Last 100 lines
docker-compose logs --tail=100 express-app
```

### Execute Commands in Container
```bash
# Open shell
docker-compose exec express-app sh

# Run npm commands
docker-compose exec express-app npm list
```

## Troubleshooting

### Port Already in Use
If port 4567 is already in use, change it in `docker-compose.yml`:
```yaml
ports:
  - "8080:3000"  # Use port 8080 instead
```

### Container Won't Start
```bash
# Check container status
docker-compose ps

# View detailed logs
docker-compose logs express-app

# Inspect container
docker inspect express-app
```

### Rebuild from Scratch
```bash
# Remove everything and rebuild
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## Production Considerations

1. **Security**: Consider running as non-root user
2. **Secrets**: Use Docker secrets for sensitive data
3. **Logging**: Configure proper log aggregation
4. **Resource Limits**: Add CPU/memory limits in docker-compose.yml
5. **Multi-stage Builds**: Already implemented for smaller image size

### Adding Resource Limits
```yaml
services:
  express-app:
    # ... other config
    deploy:
      resources:
        limits:
          cpus: '0.5'
          memory: 512M
        reservations:
          cpus: '0.25'
          memory: 256M
```

## Testing

Test the application is running:
```bash
# Using curl
curl http://localhost:4567

# Using wget
wget -qO- http://localhost:4567

# Using browser
open http://localhost:4567
```

## Clean Up

Remove all containers, networks, and volumes:
```bash
docker-compose down -v
```

Remove image:
```bash
docker rmi express-app:latest
```
