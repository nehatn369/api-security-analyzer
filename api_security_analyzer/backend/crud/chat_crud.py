from sqlalchemy.orm import Session
from models_db.chat import ChatSession, ChatMessage
from models import ChatSession as ChatSessionPydantic, ChatMessage as ChatMessagePydantic
from typing import List, Optional

def get_chat_session(db: Session, session_id: str) -> Optional[ChatSession]:
    return db.query(ChatSession).filter(ChatSession.session_id == session_id).first()

def create_chat_session(db: Session, session: ChatSessionPydantic) -> ChatSession:
    db_session = ChatSession(session_id=session.session_id)
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

def add_chat_message(db: Session, session_id: str, message: ChatMessagePydantic) -> ChatMessage:
    db_message = ChatMessage(
        session_id=db.query(ChatSession).filter(ChatSession.session_id == session_id).first().id,
        role=message.role,
        content=message.content
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message

def get_chat_messages(db: Session, session_id: str) -> List[ChatMessage]:
    session = get_chat_session(db, session_id)
    if session:
        return session.messages
    return []