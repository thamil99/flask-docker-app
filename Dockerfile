# ── Base image ────────────────────────────────────────────────────────────────
FROM python:3.12-slim

# ── Working directory ─────────────────────────────────────────────────────────
WORKDIR /app

# ── Install deps first (layer cache) ─────────────────────────────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Copy app source ───────────────────────────────────────────────────────────
COPY . .

# ── Expose Flask port ─────────────────────────────────────────────────────────
EXPOSE 5000

# ── Environment defaults (overridden by docker-compose) ───────────────────────
ENV FLASK_ENV=production \
    DB_HOST=db \
    DB_NAME=notesdb \
    DB_USER=notesuser \
    DB_PASS=notespass

# ── Start with Gunicorn (production WSGI server) ──────────────────────────────
# workers = 2  |  bind = all interfaces on port 5000
CMD ["gunicorn", "--workers=2", "--bind=0.0.0.0:5000", "app:app"]
