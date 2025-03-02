from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from application import analysis_service
from application.analysis_service import DependenciesReport, SessionNotFoundError

from . import ProjectIdRequest

router: APIRouter = APIRouter()


# Response model
class DependencyStatsResponse(BaseModel):
    report: DependenciesReport


@router.post(
    "/dependencies/report",
    response_model=DependencyStatsResponse,
    summary="Returns internal dependencies statistics",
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
def internal_dependencies_stats(request_data: ProjectIdRequest):
    """Fetch internal dependencies statistics"""
    try:
        report = analysis_service.create_report(request_data.project_id)
        return DependencyStatsResponse(report=report)
    except SessionNotFoundError:
        raise HTTPException(status_code=404, detail="Session not found")
