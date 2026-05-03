# NEXUS ESTATE
Production-grade real estate platform with JWT auth, PostgreSQL, advanced filtering, threaded comments, and Dockerized deployment.

## 🚀 Quick Start
1. Copy `.env.example` to `.env` and configure secrets
2. Run: `docker-compose up --build`
3. Open `http://localhost:3000` (frontend served via Flask static)
4. Register first user → automatically becomes admin

## 🛠 Tech Stack
- Backend: Flask + SQLAlchemy + JWT + PostgreSQL
- Frontend: Vanilla HTML/CSS/JS with glassmorphism UI
- DevOps: Docker, Docker Compose, .env management
- Features: Full-text search, nested comments, dynamic categories, 5MB image validation, role-based access

## 📡 API Endpoints
- `POST /api/auth/register`, `/api/auth/login`, `/api/auth/refresh`
- `GET /api/properties`, `POST /api/properties`
- `GET /api/properties/<id>`, `GET /api/comments/<id>`
- `POST /api/comments/<id>`, `DELETE /api/comments/<id>`

## 🌐 Deployment
Update `.env` with production DB/CLOUD/SMTP credentials. Run `docker-compose up -d`. Configure reverse proxy (Nginx) for HTTPS & static assets.