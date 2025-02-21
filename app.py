from typing import Tuple

from flask import Flask, Response, jsonify, request, send_file

from coupling.graph import create_network_graph
from coupling.lang import parse_project
from coupling.stats import create_recap
from session import create_session, destroy_session, get_session
from vcs import delete_repository, git_clone

FlaskResponse = Tuple[Response, int]
app = Flask(__name__)


@app.route("/project/setup", methods=["POST"])
def setup() -> FlaskResponse:
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"error": "Missing or invalid authorization header"}), 401

    token = auth_header.split("Bearer ")[1]
    data = request.json
    repo_url: str = data.get("repo_url")

    if not repo_url or repo_url.strip() == "":
        return jsonify({"error": "Missing repo url"}), 400

    session = create_session(repo_url)

    try:
        git_clone(repo_url, token, str(session.project_path.absolute()))
        session.dependencies = parse_project(str(session.project_path.absolute()))
        delete_repository(session.project_path)
        return jsonify({"project_id": f"{session.project_id}"}), 200
    except Exception as e:
        app.logger.error(f"Error cloning repository: {str(e)}")
        return jsonify({"error": "Failed to clone repository"}), 500


@app.route("/project/statistics", methods=["POST"])
def internal_dependencies_stats() -> FlaskResponse:
    data = request.json
    project_id = data.get("project_id")
    if not project_id:
        return jsonify({"error": "Missing project_id"}), 400

    session = get_session(project_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    stats = create_recap(session.dependencies)
    return jsonify(stats), 200


@app.route("/project/graph", methods=["POST"])
def dependency_graph() -> FlaskResponse:
    data = request.json
    project_id = data.get("project_id")
    if not project_id:
        return jsonify({"error": "Missing project_id"}), 400

    session = get_session(project_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    pdf_stream = create_network_graph(
        session.dependencies, str(session.project_path.absolute())
    )
    return send_file(
        pdf_stream,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="dependency-graph.pdf",
    )


@app.route("/project/delete/<project_id>", methods=["DELETE"])
def delete_project(project_id) -> FlaskResponse:
    session = get_session(project_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    if destroy_session(session.project_id):
        return jsonify({"message": "session deleted"}), 200
    return jsonify({"error": "Impossible to delete session"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
