from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from application import project_service
from application.session_service import SessionNotFoundError

from . import ProjectIdRequest

router = APIRouter()


@router.post(
    "/logout",
    summary="Logout from a project session",
    response_model=dict,
    responses={
        200: {
            "description": "Successful logout",
            "content": {
                "application/json": {"example": {"message": "Logged out successfully"}}
            },
        },
        404: {
            "description": "Session not found",
            "content": {
                "application/json": {"example": {"detail": "Session not found"}}
            },
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {"example": {"detail": "Impossible to logout"}}
            },
        },
    },
)
def session_logout(request_data: ProjectIdRequest):
    try:
        if project_service.logout(request_data.project_id):
            return JSONResponse(
                content={"message": "Logged out succesfully"}, status_code=200
            )
    except SessionNotFoundError:
        raise HTTPException(status_code=404, detail="Session not found")

    raise HTTPException(status_code=500, detail="Impossible to logout")
