import logging

from application import session_service
from domain.coupling.lang import parse_project
from infrastructure import session as session_management
from infrastructure.vcs import (
    create_project_path,
    delete_repository,
    git_clone,
    project_id_from_url,
)

AlreadyExistingSessionError = session_management.AlreadyExistingSessionError
BusyServerError = session_management.ServerBusyError


class CloneOperationError(Exception):
    pass


def setup_project(repo_url: str, token: str) -> str:
    project_id = project_id_from_url(repo_url)
    if session_management.session_exist_for(project_id):
        raise session_management.AlreadyExistingSessionError(project_id)
    project_path = create_project_path(project_id)

    try:
        git_clone(repo_url, token, str(project_path.absolute()))
    except Exception as e:
        delete_repository(project_path)
        logging.log(logging.INFO, f"Error cloning repository: {str(e)}")
        raise CloneOperationError()

    try:
        _session = session_management.initialize_new_session(project_id)
    except session_management.AlreadyExistingSessionError as e:
        delete_repository(project_path)
        raise e
    except session_management.ServerBusyError as e:
        delete_repository(project_path)
        raise e

    dependencies = parse_project(str(project_path.absolute()))
    delete_repository(project_path)
    session_management.update_session(_session, dependencies)
    return project_id


def delete_project(project_id: str) -> bool:
    _ = session_service._check_session_exists_for(project_id)
    return session_management.destroy_session(project_id)


def logout(project_id: str) -> bool:
    _ = session_service._check_session_exists_for(project_id)
    return session_management.logout(project_id)
