from infrastructure import session as session_management


class SessionNotFoundError(Exception):
    pass


def _check_session_exists_for(
    project_id: str, check_presistent: bool = True
) -> session_management.AnalysisSession:
    _session = (
        session_management.get_session(project_id)
        if check_presistent
        else session_management.get_cached_session(project_id)
    )
    if not _session:
        raise SessionNotFoundError()
    return _session
