from flask import Flask, jsonify, request, render_template
import json
from datetime import datetime

app = Flask(__name__)

DATA_FILE = "data.json"

# Helper: Load data
def load_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

# Helper: Save data
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ─── FRONTEND ROUTE ─────────────────────────────
# Shows the dashboard HTML page
@app.route("/")
def dashboard():
    data = load_data()
    pipelines = data["pipelines"]

    # Summary stats
    total = len(pipelines)
    success = len([p for p in pipelines if p["status"] == "Success"])
    failed = len([p for p in pipelines if p["status"] == "Failed"])
    running = len([p for p in pipelines if p["status"] == "Running"])
    success_rate = round((success / total) * 100, 1) if total > 0 else 0
    total_records = sum(p["records_processed"] for p in pipelines)

    return render_template("index.html",
        pipelines=pipelines,
        total=total,
        success=success,
        failed=failed,
        running=running,
        success_rate=success_rate,
        total_records=total_records
    )

# ─── REST API ROUTES ─────────────────────────────

# GET all pipelines
@app.route("/api/pipelines", methods=["GET"])
def get_pipelines():
    data = load_data()
    return jsonify(data["pipelines"]), 200

# GET pipeline by ID
@app.route("/api/pipelines/<int:pipeline_id>", methods=["GET"])
def get_pipeline(pipeline_id):
    data = load_data()
    pipeline = next((p for p in data["pipelines"] if p["id"] == pipeline_id), None)
    if pipeline:
        return jsonify(pipeline), 200
    return jsonify({"error": "Pipeline not found"}), 404

# GET pipelines by status
@app.route("/api/pipelines/status/<string:status>", methods=["GET"])
def get_by_status(status):
    data = load_data()
    result = [p for p in data["pipelines"] if p["status"].lower() == status.lower()]
    return jsonify(result), 200

# POST - Add new pipeline run
@app.route("/api/pipelines", methods=["POST"])
def add_pipeline():
    data = load_data()
    new_pipeline = request.get_json()
    new_pipeline["id"] = max(p["id"] for p in data["pipelines"]) + 1
    new_pipeline["start_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data["pipelines"].append(new_pipeline)
    save_data(data)
    return jsonify({"message": "Pipeline run added", "pipeline": new_pipeline}), 201

# PUT - Update pipeline status
@app.route("/api/pipelines/<int:pipeline_id>", methods=["PUT"])
def update_pipeline(pipeline_id):
    data = load_data()
    pipeline = next((p for p in data["pipelines"] if p["id"] == pipeline_id), None)
    if not pipeline:
        return jsonify({"error": "Pipeline not found"}), 404
    updates = request.get_json()
    pipeline.update(updates)
    save_data(data)
    return jsonify({"message": "Pipeline updated", "pipeline": pipeline}), 200

# DELETE - Delete pipeline run
@app.route("/api/pipelines/<int:pipeline_id>", methods=["DELETE"])
def delete_pipeline(pipeline_id):
    data = load_data()
    pipeline = next((p for p in data["pipelines"] if p["id"] == pipeline_id), None)
    if not pipeline:
        return jsonify({"error": "Pipeline not found"}), 404
    data["pipelines"].remove(pipeline)
    save_data(data)
    return jsonify({"message": "Pipeline run deleted"}), 200

if __name__ == "__main__":
    app.run(debug=True)