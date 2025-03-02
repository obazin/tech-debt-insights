from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from api.routes import ProjectIdRequest
from application import analysis_service
from application.analysis_service import SessionNotFoundError

router = APIRouter()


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
    response_class=StreamingResponse,
)
def dependency_graph(request_data: ProjectIdRequest):
    try:
        pdf_stream = analysis_service.create_graph(request_data.project_id)
        return StreamingResponse(
            pdf_stream,
            media_type="application/pdf",
            headers={
                "Content-Disposition": 'attachment; filename="dependency-graph.pdf"',
            },
        )
    except SessionNotFoundError:
        raise HTTPException(status_code=404, detail="Session not found")
