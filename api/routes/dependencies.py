from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from application import analysis_service
from application.analysis_service import DependencyList, SessionNotFoundError

from . import ProjectIdRequest

router: APIRouter = APIRouter()


# Response model
class DependencyListResponse(BaseModel):
    dependencies: DependencyList


@router.post(
    "/dependencies/list",
    response_model=DependencyListResponse,
    summary="Returns a list of internal dependencies",
    responses={
        400: {
            "description": "Invalid request",
            "content": {"application/json": {"example": {"detail": "Bad request"}}},
        },
        404: {
            "description": "Session not found",
            "content": {
                "application/json": {"example": {"detail": "Session not found"}}
            },
        },
    },
)
def internal_dependencies_list(request_data: ProjectIdRequest):
    try:
        dependencies = analysis_service.get_dependencies(request_data.project_id)
        return DependencyListResponse(dependencies=dependencies)
    except SessionNotFoundError:
        raise HTTPException(status_code=404, detail="Session not found")
