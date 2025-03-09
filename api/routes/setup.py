from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from application.project_service import (
    AlreadyExistingSessionError,
    BusyServerError,
    CloneOperationError,
    setup_project,
)

router: APIRouter = APIRouter()


# Request Models
class ProjectSetupRequest(BaseModel):
    repo_url: str


class ProjectSetupResponse(BaseModel):
    project_id: str


# Dependency: Extract Authorization header
def get_auth_token(authorization: Optional[str] = Header(None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401, detail="Missing or invalid authorization header"
        )
    return authorization.split("Bearer ")[1]


@router.post(
    "/setup",
    response_model=ProjectSetupResponse,
    summary="Initialize an analysis session",
    description="Creates a new project setup by cloning the given repository URL and returning a project ID, which the client should store",
    responses={
        400: {
            "description": "Missing repo URL",
            "content": {
                "application/json": {"example": {"detail": "Missing repo url"}}
            },
        },
        401: {
            "description": "Already existing session",
            "content": {
                "application/json": {"example": {"detail": "Already existing session"}}
            },
        },
        403: {
            "description": "Not able to clone project",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Impossible to clone repository with provided token at given url"
                    }
                }
            },
        },
        429: {
            "description": "Server busy",
            "content": {
                "application/json": {
                    "example": {"detail": "Server Busy, too many requests"}
                }
            },
        },
    },
)
def setup(request_data: ProjectSetupRequest, token: str = Depends(get_auth_token)):
    repo_url = request_data.repo_url.strip()
    if not repo_url:
        raise HTTPException(status_code=400, detail="Missing repo url")

    try:
        project_id = setup_project(repo_url, token)
    except AlreadyExistingSessionError:
        raise HTTPException(status_code=401, detail="Already existing session")
    except BusyServerError:
        raise HTTPException(status_code=429, detail="Server busy, too many requests")
    except CloneOperationError:
        raise HTTPException(
            status_code=403,
            detail="Failed to clone repository with provided token at given url",
        )

    return JSONResponse(content={"project_id": project_id}, status_code=200)
