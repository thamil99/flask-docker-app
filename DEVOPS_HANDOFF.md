# 📋 Developer Handoff — NoteVault v2.0
# From: Dev  →  To: DevOps

---

## 🔀 What Changed (git log simulation)

```
commit a3f91c2  feat: add note colour-coding and pin feature
commit 8b2d047  feat: notes CRUD API (GET / POST / PUT / DELETE)
commit 6e14d1a  feat: user auth — register, login, logout, sessions
commit 4509f1b  feat: PostgreSQL models — users + notes tables
commit 2c18b01  refactor: swap sqlite → psycopg2 + postgres
commit 1a0de8f  chore: add gunicorn, psycopg2-binary to requirements
commit 0f7c3b9  chore: update Dockerfile CMD to gunicorn
```

---

## 🗂 New Project Structure

```
flask-notes-app/
├── app.py                  ← Flask app (auth + notes API)
├── requirements.txt        ← flask, psycopg2-binary, gunicorn, werkzeug
├── Dockerfile              ← builds the web container (gunicorn)
├── docker-compose.yml      ← 3-service stack definition
├── .dockerignore
├── nginx/
│   └── default.conf        ← reverse proxy config
└── templates/
    ├── auth.html           ← login + register page
    └── notes.html          ← notes dashboard
```

---

## 🌐 Services & Ports

| Service | Image              | Internal Port | Exposed |
|---------|--------------------|---------------|---------|
| nginx   | nginx:1.25-alpine  | 80            | ✅ :80  |
| web     | (built locally)    | 5000          | ❌ internal only |
| db      | postgres:16-alpine | 5432          | ❌ internal only |

Traffic flow:  **Browser → nginx:80 → web:5000 → db:5432**

---

## 🔑 Environment Variables (web service)

| Variable   | Default value              | Notes                        |
|------------|----------------------------|------------------------------|
| SECRET_KEY | change-me-in-production     | Flask session signing key    |
| DB_HOST    | db                         | Matches compose service name |
| DB_NAME    | notesdb                    |                              |
| DB_USER    | notesuser                  |                              |
| DB_PASS    | notespass                  |                              |

---

## ✅ DevOps Checklist

- [ ] `docker compose up --build -d`
- [ ] Verify all 3 containers are running: `docker compose ps`
- [ ] Hit http://localhost — should see login page
- [ ] Register a user, create notes, confirm data persists after restart
- [ ] Check logs: `docker compose logs web`
- [ ] Check DB health: `docker compose exec db pg_isready -U notesuser`
- [ ] Inspect network: `docker network ls`
- [ ] Confirm web has no exposed port (only nginx is public)

---

## 🧪 Useful Commands

```bash
# Build and start all services (detached)
docker compose up --build -d

# Tail all logs
docker compose logs -f

# Tail only web logs
docker compose logs -f web

# Shell into Flask container
docker compose exec web bash

# Shell into Postgres
docker compose exec db psql -U notesuser -d notesdb

# List all tables in DB
docker compose exec db psql -U notesuser -d notesdb -c "\dt"

# Stop everything
docker compose down

# Stop + delete volumes (wipes DB data)
docker compose down -v

# Rebuild only the web service
docker compose up --build web -d
```

---

## ⚠️ Known Dev Notes

- `app.py` retries the DB connection 10x on startup (3s apart) — handles
  the race condition where Postgres isn't ready when Flask starts.
- `SECRET_KEY` **must** be changed before any real deployment.
- Gunicorn runs with 2 workers — tune for your host CPU count.
