import logging
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from domain.coupling.lang import parse_project
from api.session import create_session
from vcs import delete_repository, git_clone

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

    session = create_session(repo_url)

    try:
        git_clone(repo_url, token, str(session.project_path.absolute()))
        session.dependencies = parse_project(str(session.project_path.absolute()))
        delete_repository(session.project_path)
        return JSONResponse(
            content={"project_id": str(session.project_id)}, status_code=200
        )
    except Exception as e:
        # find equivalent of : app.logger.error(f"Error cloning repository: {str(e)}")

        logging.log(logging.INFO, f"Error cloning repository: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to clone repository")
