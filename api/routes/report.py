from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from domain.coupling.stats import DependenciesReport, create_recap
from api.session import get_session, update_last_access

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
    session = get_session(request_data.project_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    update_last_access(session.project_id)
    report = create_recap(session.dependencies)
    return DependencyStatsResponse(report=report)
