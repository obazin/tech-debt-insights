from typing import Optional

from google.cloud import firestore

db = firestore.Client(database="client-projects")
COLLECTION = "AnalysisSession"


def session_saved_for(project_id: str) -> bool:
    return db.collection(COLLECTION).document(project_id).get().exists


def load_analysis_session(project_id: str) -> Optional[dict]:
    document = db.collection(COLLECTION).document(project_id).get()
    if document.exists:
        return document.to_dict()
    return None


def save_analysis_session(project_id: str, session: dict):
    db.collection(COLLECTION).document(project_id).set(session)


def delete_analysis_session(project_id: str):
    db.collection(COLLECTION).document(project_id).delete()
