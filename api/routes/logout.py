from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from api.session import get_cached_session, logout

router = APIRouter()


# Request model
class ProjectIdRequest(BaseModel):
    project_id: str


class ProjectIdPath(BaseModel):
    project_id: str


@router.post("/logout", summary="Logout from a project session", response_model=dict)
def session_logout(request_data: ProjectIdRequest):
    session = get_cached_session(request_data.project_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if logout(session.project_id):
        return JSONResponse(
            content={"message": "Logged out succesfully"}, status_code=200
        )

    raise HTTPException(status_code=500, detail="Impossible to logout")
