from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from application import project_service
from application.session_service import SessionNotFoundError

router = APIRouter()


@router.delete(
    "/{project_id}",
    summary="Delete a project session",
    response_model=dict,
    responses={
        200: {
            "description": "Session deleted",
            "content": {
                "application/json": {"example": {"message": "Session deleted"}}
            },
        },
        401: {
            "description": "Session not found",
            "content": {
                "application/json": {"example": {"detail": "Session not found"}}
            },
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {"detail": "Impossible to delete session"}
                }
            },
        },
    },
)
def delete_project(project_id: str):
    """
    Deletes a session for a given project ID.

    - **project_id**: The unique identifier of the project.
    - Returns a success message if deleted, or an error if not found.
    """
    try:
        if project_service.delete_project(project_id):
            return JSONResponse(content={"message": "Session deleted"}, status_code=200)
    except SessionNotFoundError:
        raise HTTPException(status_code=401, detail="Session not found")

    raise HTTPException(status_code=500, detail="Impossible to delete session")
