import logging
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from api.session import (
    AlreadyExistingSessionError,
    ServerBusyError,
    create_session,
    update_session,
)
from cloning import (
    create_project_path,
    delete_repository,
    git_clone,
    project_id_from_url,
)
from domain.coupling.lang import parse_project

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
    responses={
        400: {"model": ProjectSetupResponse},
        401: {"model": ProjectSetupResponse},
        500: {"model": ProjectSetupResponse},
    },
)
def setup(request_data: ProjectSetupRequest, token: str = Depends(get_auth_token)):
    repo_url = request_data.repo_url.strip()
    if not repo_url:
        raise HTTPException(status_code=400, detail="Missing repo url")

    # get project_id
    project_id = project_id_from_url(repo_url)

    try:
        session = create_session(project_id)
    except AlreadyExistingSessionError:
        raise HTTPException(status_code=401, detail="Already existing session")
    except ServerBusyError:
        raise HTTPException(status_code=500, detail="Server busy")

    # create path to clone project
    project_path = create_project_path(project_id)

    try:
        git_clone(repo_url, token, str(project_path.absolute()))
    except Exception as e:
        logging.log(logging.INFO, f"Error cloning repository: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to clone repository")

    dependencies = parse_project(str(project_path.absolute()))
    update_session(session, dependencies)

    delete_repository(project_path)
    return JSONResponse(
        content={"project_id": str(session.project_id)}, status_code=200
    )
