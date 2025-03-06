from fastapi import FastAPI

from api.routes import (
    delete,
    dependencies,
    graph,
    logout,
    report,
    setup,
)  # Import all route files

app = FastAPI(
    title="Codebase Internal Dependencies API",
    description="API providing internal dependencies analysis",
)

# Register routers
app.include_router(setup.router, prefix="/project", tags=["Project Session Management"])
app.include_router(report.router, prefix="/project", tags=["Analysis"])
app.include_router(dependencies.router, prefix="/project", tags=["Analysis"])
app.include_router(graph.router, prefix="/project", tags=["Analysis"])
app.include_router(
    delete.router, prefix="/project", tags=["Project Session Management"]
)
app.include_router(
    logout.router, prefix="/project", tags=["Project Session Management"]
)
