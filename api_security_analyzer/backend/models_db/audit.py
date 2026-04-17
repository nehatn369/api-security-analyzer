from sqlalchemy import Column, Integer, String, DateTime, Text, Float, JSON, ForeignKey
from sqlalchemy.sql import func
from database import Base

class AnalysisReport(Base):
    __tablename__ = "analysis_reports"

    id = Column(Integer, primary_key=True, index=True)
    api_url = Column(String)
    analysis_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    total_risk_score = Column(Float)
    risk_level = Column(String)  # Low, Medium, High, Critical
    endpoints_analyzed = Column(Integer)
    report_hash = Column(String, nullable=True)  # SHA-256 hash for blockchain
    blockchain_tx_hash = Column(String, nullable=True)  # Transaction hash
    vulnerabilities_data = Column(JSON)  # Store vulnerabilities as JSON
    recommendations_data = Column(JSON)  # Store recommendations as JSON
    security_headers_data = Column(JSON)  # Store headers as JSON

class VulnerabilityRecord(Base):
    __tablename__ = "vulnerability_records"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, index=True)
    type = Column(String)
    severity = Column(String)
    score = Column(Float)
    description = Column(Text)
    affected_endpoint = Column(String)
    remediation = Column(Text)
    owasp_category = Column(String)

class ReportHash(Base):
    __tablename__ = "report_hashes"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("analysis_reports.id"))
    hash_value = Column(String, unique=True)  # SHA-256 hash
    blockchain_tx_hash = Column(String, nullable=True)
    ipfs_cid = Column(String, nullable=True)  # IPFS Content Identifier
    created_at = Column(DateTime(timezone=True), server_default=func.now())