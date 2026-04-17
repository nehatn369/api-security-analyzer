from sqlalchemy.orm import Session
from models_db.security import SecurityState, Alert, SecurityHistory
from typing import List
from datetime import datetime

def get_security_state(db: Session) -> SecurityState:
    state = db.query(SecurityState).first()
    if not state:
        state = SecurityState()
        db.add(state)
        db.commit()
        db.refresh(state)
    return state

def update_security_state(db: Session, trust_score: float = None, incident_count: int = None) -> SecurityState:
    state = get_security_state(db)
    if trust_score is not None:
        state.trust_score = trust_score
    if incident_count is not None:
        state.incident_count = incident_count
    db.commit()
    db.refresh(state)
    return state

def create_alert(db: Session, alert_data: dict) -> Alert:
    # Parse timestamp if it's a string
    timestamp = alert_data.get("timestamp")
    if isinstance(timestamp, str):
        try:
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except:
            timestamp = datetime.now()

    alert = Alert(
        alert_id=alert_data["alert_id"],
        attack_type=alert_data["attack_type"],
        pattern=alert_data["pattern"],
        description=alert_data["description"],
        endpoint=alert_data["endpoint"],
        source_ip=alert_data.get("source_ip"),
        timestamp=timestamp,
        status=alert_data.get("status", "open")
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert

def get_alerts(db: Session, limit: int = 50) -> List[Alert]:
    return db.query(Alert).order_by(Alert.timestamp.desc()).limit(limit).all()

def add_security_history(db: Session, history_data: dict) -> SecurityHistory:
    history = SecurityHistory(
        attack_type=history_data["attack_type"],
        new_score=history_data["new_score"],
        reason=history_data["reason"]
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    return history