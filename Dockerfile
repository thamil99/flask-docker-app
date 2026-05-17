# ── Step 1: Choose a base image ──────────────────────────────────────────────
# We start from an official Python image (slim = smaller size)
FROM python:3.12-slim

# ── Step 2: Set the working directory inside the container ────────────────────
# All subsequent commands run from this folder
WORKDIR /app

# ── Step 3: Copy dependency list first (Docker layer caching trick) ───────────
# If requirements.txt hasn't changed, Docker skips re-installing packages
COPY requirements.txt .

# ── Step 4: Install Python dependencies ──────────────────────────────────────
RUN pip install --no-cache-dir -r requirements.txt

# ── Step 5: Copy the rest of the app source code ─────────────────────────────
COPY . .

# ── Step 6: Tell Docker which port the app listens on (documentation only) ───
EXPOSE 5000

# ── Step 7: Set an environment variable ──────────────────────────────────────
ENV FLASK_ENV=production

# ── Step 8: Define the command to run when the container starts ───────────────
CMD ["python", "app.py"]
