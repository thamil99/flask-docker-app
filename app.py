from flask import Flask, render_template, request, jsonify
from datetime import datetime
import socket
import os

app = Flask(__name__)

tasks = []

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/info")
def info():
    return jsonify({
        "hostname": socket.gethostname(),
        "container_id": socket.gethostname(),
        "python_env": os.environ.get("FLASK_ENV", "production"),
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "message": "Running inside Docker! 🐳"
    })

@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    return jsonify(tasks)

@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = request.get_json()
    task = {
        "id": len(tasks) + 1,
        "text": data.get("text", ""),
        "done": False,
        "created": datetime.now().strftime("%H:%M:%S")
    }
    tasks.append(task)
    return jsonify(task), 201

@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    global tasks
    tasks = [t for t in tasks if t["id"] != task_id]
    return jsonify({"status": "deleted"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
