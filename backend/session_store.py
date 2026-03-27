from enum import Enum
from typing import Dict, Optional, List
import uuid
from pydantic import BaseModel

class SessionPhase(str, Enum):
    TEACHING = "TEACHING"
    INTERACTION = "INTERACTION"
    ASSESSMENT = "ASSESSMENT"
    END = "END"

class SessionState(BaseModel):
    session_id: str
    phase: SessionPhase = SessionPhase.TEACHING
    interaction_count: int = 0
    assessment_score: int = 0
    history: List[Dict] = []

# In-memory store
_sessions: Dict[str, SessionState] = {}

def create_session() -> SessionState:
    session_id = str(uuid.uuid4())
    session = SessionState(session_id=session_id)
    _sessions[session_id] = session
    return session

def get_session(session_id: str) -> Optional[SessionState]:
    return _sessions.get(session_id)

def update_session(session: SessionState):
    _sessions[session.session_id] = session
