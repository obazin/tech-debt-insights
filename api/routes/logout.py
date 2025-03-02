from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from application import project_service
from application.session_service import SessionNotFoundError

router = APIRouter()


# Request model
class ProjectIdRequest(BaseModel):
    project_id: str


@router.post("/logout", summary="Logout from a project session", response_model=dict)
def session_logout(request_data: ProjectIdRequest):
    try:
        if project_service.logout(request_data.project_id):
            return JSONResponse(
                content={"message": "Logged out succesfully"}, status_code=200
            )
    except SessionNotFoundError:
        raise HTTPException(status_code=404, detail="Session not found")

    raise HTTPException(status_code=500, detail="Impossible to logout")
