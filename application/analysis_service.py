from io import BytesIO
from typing import List

from application import session_service
from domain.coupling import graph
from domain.coupling import stats as analysis
from domain.coupling.lang import InternalDependency
from infrastructure import session as session_management

DependencyList = List[InternalDependency]

SessionNotFoundError = session_service.SessionNotFoundError
DependenciesReport = analysis.DependenciesReport


def create_report(project_id: str) -> DependenciesReport:
    session = session_service._check_session_exists_for(project_id)
    return analysis.create_recap(session.dependencies)


def create_graph(project_id: str) -> BytesIO:
    session = session_service._check_session_exists_for(project_id)
    return graph.create_network_graph(session.dependencies)


def get_dependencies(project_id: str) -> DependencyList:
    dependencies = session_management.get_dependencies(project_id)
    if dependencies is None:
        raise SessionNotFoundError()
    return dependencies
