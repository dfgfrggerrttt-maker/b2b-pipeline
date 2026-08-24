Deployment Guide
==================================================

Render (Easiest):
1. Push to GitHub
2. Connect to Render
3. Use render.yaml
4. Deploy

Docker:
docker-compose -f deploy/docker-compose.prod.yml up -d

Environment Variables:
See .env.example for all variables

Pre-deployment Checklist:
- Environment variables configured
- Strong secrets
- HTTPS enabled
- Database backup configured
- Debug mode disabled