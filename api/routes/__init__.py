from pydantic import BaseModel


# Request model
class ProjectIdRequest(BaseModel):
    project_id: str
