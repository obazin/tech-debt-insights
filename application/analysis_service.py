from application import session_service
from domain.coupling import stats as analysis
from domain.coupling import graph
from io import BytesIO

SessionNotFoundError = session_service.SessionNotFoundError
DependenciesReport = analysis.DependenciesReport


def create_report(project_id: str) -> DependenciesReport:
    session = session_service._check_session_exists_for(project_id)
    return analysis.create_recap(session.dependencies)


def create_graph(project_id: str) -> BytesIO:
    session = session_service._check_session_exists_for(project_id)
    return graph.create_network_graph(session.dependencies)
