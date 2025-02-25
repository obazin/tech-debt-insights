import os
from dataclasses import dataclass
from hashlib import md5
from pathlib import Path
from typing import Optional

from domain.coupling.lang.base import InternalDependency


@dataclass
class AnalysisSession:
    project_id: str
    project_path: Path
    dependencies: list[InternalDependency]


_sessions: dict[str, AnalysisSession] = {}


def create_session(project_url: str) -> AnalysisSession:
    project_id = md5(project_url.encode()).hexdigest()
    project_path = (
        Path(os.getcwd()).joinpath("repositories").joinpath(project_id).absolute()
    )
    project_path.mkdir(parents=True, exist_ok=False)

    session = AnalysisSession(project_id, project_path, [])
    _sessions[project_id] = session
    return session


def get_session(project_id: str) -> Optional[AnalysisSession]:
    try:
        session = _sessions[project_id]
        return session
    except Exception as e:
        print(e)
        return None


def destroy_session(project_id) -> bool:
    del _sessions[project_id]
    return True
