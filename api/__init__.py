from fastapi import FastAPI

from api.routes import delete, graph, report, setup  # Import all route files

app = FastAPI(
    title="Codebase Internal Dependencies API",
    description="API for managing technical debt analysis",
)

# Register routers
app.include_router(setup.router, prefix="/project", tags=["Project Setup"])
app.include_router(report.router, prefix="/project", tags=["Report"])
app.include_router(graph.router, prefix="/project", tags=["Dependency Graph"])
app.include_router(delete.router, prefix="/project", tags=["Delete"])
