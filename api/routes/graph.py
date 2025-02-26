from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from domain.coupling.graph import create_network_graph
from api.session import get_session, update_last_access

router = APIRouter()


# Request model
class ProjectIdRequest(BaseModel):
    project_id: str


@router.post(
    "/dependencies/graph",
    responses={
        200: {
            "content": {"application/pdf": {}},
            "description": "PDF file containing the dependency graph.",
            "headers": {
                "Content-Disposition": {
                    "description": "Indicates that the response should be downloaded as an attachment",
                    "schema": {"type": "string"},
                }
            },
        },
        404: {"description": "Session not found"},
    },
    response_class=FileResponse,
)
def dependency_graph(request_data: ProjectIdRequest):
    session = get_session(request_data.project_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    update_last_access(session.project_id)
    pdf_stream = create_network_graph(
        session.dependencies, str(session.project_path.absolute())
    )

    return FileResponse(
        pdf_stream,
        media_type="application/pdf",
        filename="dependency-graph.pdf",
    )
