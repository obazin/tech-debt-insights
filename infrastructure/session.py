import logging
import time
from dataclasses import asdict, dataclass
from typing import List, Optional

from domain.coupling.lang.base import InternalDependency
from infrastructure import storage

logging.basicConfig(level=logging.INFO)


class AlreadyExistingSessionError(Exception):
    def __init__(self, project_id: str):
        self.project_id = project_id


class ServerBusyError(Exception):
    pass


@dataclass
class AnalysisSession:
    project_id: str
    dependencies: list[InternalDependency]
    creation_time: float
    last_access_time: float

    def to_dict(self):
        session_dict = asdict(self)
        del session_dict["last_access_time"]
        return session_dict

    @classmethod
    def from_dict(cls, data: dict) -> "AnalysisSession":
        return cls(
            project_id=data["project_id"],
            dependencies=[
                InternalDependency.from_dict(dependency)
                for dependency in data["dependencies"]
            ],
            creation_time=data["creation_time"],
            # If last_access_time is not stored, provide a default or skip
            last_access_time=time.time(),
        )


_sessions: dict[str, AnalysisSession] = {}


def _remove_session_from_cache(identifier: str) -> bool:
    try:
        del _sessions[identifier]
    except KeyError:
        return False
    return True


def _purge_old_sessions() -> None:
    current_time = time.time()
    sessions_to_remove: list[str] = []
    for identifier, session in _sessions.items():
        if current_time - session.last_access_time > 3600.0:
            sessions_to_remove.append(identifier)
    for identifier in sessions_to_remove:
        _ = _remove_session_from_cache(identifier)


def initialize_new_session(project_id: str) -> AnalysisSession:
    _purge_old_sessions()

    # Early exit in these 2 cases
    if len(_sessions) >= 100:
        raise ServerBusyError
    if get_session(project_id) is not None:
        raise AlreadyExistingSessionError(project_id)

    current_epoch_time = time.time()
    session = AnalysisSession(project_id, [], current_epoch_time, current_epoch_time)
    _sessions[project_id] = session
    return session


def session_exist_for(project_id) -> bool:
    if _sessions.get(project_id) is None:
        return storage.session_saved_for(project_id)
    return True


def update_session(
    session: AnalysisSession, dependencies: list[InternalDependency]
) -> None:
    session.dependencies = dependencies
    session_document = session.to_dict()
    logging.log(logging.INFO, f"Will save session : {session_document}")
    storage.save_analysis_session(session.project_id, session_document)


def get_session(project_id: str) -> Optional[AnalysisSession]:
    _purge_old_sessions()
    if len(_sessions) >= 100:
        raise ServerBusyError()

    session = _sessions.get(project_id)
    if session is not None:
        session.last_access_time = time.time()
        return session

    session_dict = storage.load_analysis_session(project_id)
    if session_dict is not None and len(session_dict) > 0:
        session = AnalysisSession.from_dict(session_dict)
        logging.log(logging.INFO, f"Loaded session : {session_dict}")
        session.last_access_time = time.time()
        _sessions[session.project_id] = session
        return session

    return None


def get_dependencies(project_id: str) -> Optional[List[InternalDependency]]:
    session = get_session(project_id)
    return session.dependencies if session is not None else None


def get_cached_session(project_id: str) -> Optional[AnalysisSession]:
    return _sessions.get(project_id)


def logout(project_id: str) -> bool:
    return _remove_session_from_cache(project_id)


def destroy_session(project_id: str) -> bool:
    _ = _remove_session_from_cache(project_id)
    storage.delete_analysis_session(project_id)
    return True
