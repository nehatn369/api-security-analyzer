from sqlalchemy import Column, Integer, String, DateTime, Text, Float, JSON, Boolean
from sqlalchemy.sql import func
from database import Base

class SecurityState(Base):
    __tablename__ = "security_states"

    id = Column(Integer, primary_key=True, index=True)
    trust_score = Column(Float, default=100.0)
    incident_count = Column(Integer, default=0)
    last_updated = Column(DateTime(timezone=True), server_default=func.now())

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(String, unique=True)
    attack_type = Column(String)
    pattern = Column(String)
    description = Column(Text)
    endpoint = Column(String)
    source_ip = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String, default="open")  # open, resolved, false_positive

class SecurityHistory(Base):
    __tablename__ = "security_history"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    attack_type = Column(String)
    new_score = Column(Float)
    reason = Column(String)