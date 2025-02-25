from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from api.session import destroy_session, get_session

router = APIRouter()


# Request model
class ProjectIdRequest(BaseModel):
    project_id: str


class ProjectIdPath(BaseModel):
    project_id: str


@router.delete("/{project_id}", summary="Delete a project session", response_model=dict)
def delete_project(project_id: str):
    """
    Deletes a session for a given project ID.

    - **project_id**: The unique identifier of the project.
    - Returns a success message if deleted, or an error if not found.
    """
    session = get_session(project_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if destroy_session(session.project_id):
        return JSONResponse(content={"message": "Session deleted"}, status_code=200)

    raise HTTPException(status_code=500, detail="Impossible to delete session")
