from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from coupling.graph import create_network_graph
from coupling.lang import parse_project
from coupling.stats import create_recap
from session import create_session, destroy_session, get_session
from vcs import delete_repository, git_clone

app = FastAPI()


# Request Models
class ProjectSetupRequest(BaseModel):
    repo_url: str


class ProjectIdRequest(BaseModel):
    project_id: str


# Dependency: Extract Authorization header
def get_auth_token(authorization: Optional[str] = Header(None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401, detail="Missing or invalid authorization header"
        )
    return authorization.split("Bearer ")[1]


@app.post("/project/setup")
def setup(request_data: ProjectSetupRequest, token: str = Depends(get_auth_token)):
    repo_url = request_data.repo_url.strip()
    if not repo_url:
        raise HTTPException(status_code=400, detail="Missing repo url")

    session = create_session(repo_url)

    try:
        git_clone(repo_url, token, str(session.project_path.absolute()))
        session.dependencies = parse_project(str(session.project_path.absolute()))
        delete_repository(session.project_path)
        return JSONResponse(
            content={"project_id": str(session.project_id)}, status_code=200
        )
    except Exception as e:
        app.logger.error(f"Error cloning repository: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to clone repository")


@app.post("/project/statistics")
def internal_dependencies_stats(request_data: ProjectIdRequest):
    session = get_session(request_data.project_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    stats = create_recap(session.dependencies)
    return JSONResponse(content=stats, status_code=200)


@app.post("/project/graph")
def dependency_graph(request_data: ProjectIdRequest):
    session = get_session(request_data.project_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    pdf_stream = create_network_graph(
        session.dependencies, str(session.project_path.absolute())
    )

    return FileResponse(
        pdf_stream,
        media_type="application/pdf",
        filename="dependency-graph.pdf",
    )


@app.delete("/project/delete/{project_id}")
def delete_project(project_id: str):
    session = get_session(project_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if destroy_session(session.project_id):
        return JSONResponse(content={"message": "Session deleted"}, status_code=200)

    raise HTTPException(status_code=500, detail="Impossible to delete session")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=5000)
