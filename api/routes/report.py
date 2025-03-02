from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from application import analysis_service
from application.analysis_service import DependenciesReport, SessionNotFoundError

router: APIRouter = APIRouter()


# Request model
class ProjectIdRequest(BaseModel):
    project_id: str


# Response model
class DependencyStatsResponse(BaseModel):
    report: DependenciesReport


@router.post(
    "/dependencies/report",
    summary="Returns internal dependencies statistics",
    responses={400: {"model": ProjectIdRequest}, 404: {"model": ProjectIdRequest}},
)
def internal_dependencies_stats(request_data: ProjectIdRequest):
    """Fetch internal dependencies statistics"""
    try:
        report = analysis_service.create_report(request_data.project_id)
        return DependencyStatsResponse(report=report)
    except SessionNotFoundError:
        raise HTTPException(status_code=404, detail="Session not found")
