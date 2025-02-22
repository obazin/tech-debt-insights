from fastapi import FastAPI
from api.routes import setup, stats, graph, delete  # Import all route files

app = FastAPI(
    title="Codebase Internal Dependencies API",
    description="API for managing technical debt analysis",
)

# Register routers
app.include_router(setup.router, prefix="/project", tags=["Project"])
app.include_router(stats.router, prefix="/project", tags=["Statistics"])
app.include_router(graph.router, prefix="/project", tags=["Dependency Graph"])
app.include_router(delete.router, prefix="/project", tags=["Delete"])
