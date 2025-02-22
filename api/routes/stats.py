from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

from session import get_session
from coupling.stats import create_recap

router: APIRouter = APIRouter()


# Request model
class ProjectIdRequest(BaseModel):
    project_id: str


# TODO: To implement with InternalDependency dataclass
# Response model
class DependencyStat(BaseModel):
    name: str
    version: str
    usage_count: int


class DependencyStatsResponse(BaseModel):
    statistics: List[DependencyStat]


# TODO: Define Response Model
@router.post(
    "/dependencies/statistics",
    summary="Returns internal dependencies statistics",
    responses={400: {"model": ProjectIdRequest}, 404: {"model": ProjectIdRequest}},
)
def internal_dependencies_stats(request_data: ProjectIdRequest):
    """Fetch internal dependencies statistics"""
    session = get_session(request_data.project_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    stats = create_recap(session.dependencies)
    return DependencyStatsResponse(statistics=stats)
