from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from session import destroy_session, get_session

router = APIRouter()


# Request model
class ProjectIdRequest(BaseModel):
    project_id: str


@router.delete("")
def delete_project(request_data: ProjectIdRequest):
    session = get_session(request_data.project_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if destroy_session(session.project_id):
        return JSONResponse(content={"message": "Session deleted"}, status_code=200)

    raise HTTPException(status_code=500, detail="Impossible to delete session")
