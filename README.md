# 🐳 Flask Docker Practice App

A simple Flask web app designed for Docker beginners.
Includes a task manager UI and a container info panel so you can
*see* Docker working in real time.

---

## 📁 Project Structure

```
flask-docker-app/
├── app.py              ← Flask application (routes & API)
├── requirements.txt    ← Python dependencies
├── Dockerfile          ← Instructions to build the image
├── .dockerignore       ← Files to exclude from the image
└── templates/
    └── index.html      ← Frontend UI
```

---

## 🚀 Quick Start

### 1. Build the Docker image
```bash
docker build -t flask-docker-app .
```
> `-t flask-docker-app` gives your image a name (tag).

### 2. Run the container
```bash
docker run -p 5000:5000 flask-docker-app
```
> `-p 5000:5000` maps port 5000 on your machine → port 5000 in the container.

### 3. Open the app
Visit: **http://localhost:5000**

---

## 🧪 Useful Docker Commands to Practice

| Command | What it does |
|---|---|
| `docker images` | List all images on your machine |
| `docker ps` | Show running containers |
| `docker ps -a` | Show all containers (including stopped) |
| `docker stop <id>` | Stop a running container |
| `docker rm <id>` | Delete a container |
| `docker rmi flask-docker-app` | Delete the image |
| `docker logs <id>` | View container output logs |
| `docker exec -it <id> bash` | Open a shell inside the container |

---

## 🔁 Run in Detached Mode (Background)
```bash
docker run -d -p 5000:5000 --name myapp flask-docker-app
```
> `-d` runs it in the background. `--name myapp` gives the container a friendly name.

Stop it with:
```bash
docker stop myapp
```

---

## 💡 What the App Does

- **Container Info panel** — shows hostname (= container ID), server time, environment
- **Activity Log** — logs every HTTP request you trigger
- **Task Manager** — add/delete tasks via a REST API (GET, POST, DELETE)

---

## 📚 What You're Practising

- Writing a `Dockerfile` from scratch
- Building images with `docker build`
- Running containers with port mapping
- Environment variables inside containers
- The image → container lifecycle
