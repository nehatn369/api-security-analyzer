from sqlalchemy.orm import Session
from models_db.audit import AnalysisReport, VulnerabilityRecord, ReportHash
from models import SecurityAnalysisResult, Vulnerability
from blockchain import blockchain_service
from typing import List, Optional
from datetime import datetime

def create_analysis_report(db: Session, result: SecurityAnalysisResult) -> AnalysisReport:
    # Calculate hash and store on blockchain
    report_data = {
        "api_url": result.api_url,
        "analysis_timestamp": result.analysis_timestamp,
        "total_risk_score": result.total_risk_score,
        "risk_level": result.risk_level,
        "vulnerabilities": [v.dict() for v in result.vulnerabilities],
        "endpoints_analyzed": result.endpoints_analyzed
    }

    report_hash = blockchain_service.calculate_report_hash(report_data)
    blockchain_tx = blockchain_service.store_hash_on_blockchain(report_hash)

    # Parse timestamp
    timestamp = result.analysis_timestamp
    if isinstance(timestamp, str):
        try:
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except:
            timestamp = datetime.now()

    report = AnalysisReport(
        api_url=result.api_url,
        analysis_timestamp=timestamp,
        total_risk_score=result.total_risk_score,
        risk_level=result.risk_level.value if hasattr(result.risk_level, 'value') else str(result.risk_level),
        endpoints_analyzed=result.endpoints_analyzed,
        report_hash=report_hash,
        blockchain_tx_hash=blockchain_tx,
        vulnerabilities_data=[v.dict() for v in result.vulnerabilities],
        recommendations_data=result.recommendations,
        security_headers_data=result.security_headers
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    # Store individual vulnerabilities
    for vuln in result.vulnerabilities:
        vuln_record = VulnerabilityRecord(
            report_id=report.id,
            type=vuln.type.value if hasattr(vuln.type, 'value') else str(vuln.type),
            severity=vuln.severity.value if hasattr(vuln.severity, 'value') else str(vuln.severity),
            score=vuln.score,
            description=vuln.description,
            affected_endpoint=vuln.affected_endpoint,
            remediation=vuln.remediation,
            owasp_category=vuln.owasp_category
        )
        db.add(vuln_record)

    # Store hash record
    hash_record = ReportHash(
        report_id=report.id,
        hash_value=report_hash,
        blockchain_tx_hash=blockchain_tx
    )
    db.add(hash_record)

    db.commit()
    return report

def get_analysis_reports(db: Session, limit: int = 10) -> List[AnalysisReport]:
    return db.query(AnalysisReport).order_by(AnalysisReport.analysis_timestamp.desc()).limit(limit).all()

def get_report_by_hash(db: Session, hash_value: str) -> Optional[AnalysisReport]:
    hash_record = db.query(ReportHash).filter(ReportHash.hash_value == hash_value).first()
    if hash_record:
        return db.query(AnalysisReport).filter(AnalysisReport.id == hash_record.report_id).first()
    return None

def verify_report_integrity(db: Session, report_id: int) -> bool:
    report = db.query(AnalysisReport).filter(AnalysisReport.id == report_id).first()
    if not report or not report.report_hash:
        return False

    # Recalculate hash from stored data
    current_data = {
        "api_url": report.api_url,
        "analysis_timestamp": report.analysis_timestamp.isoformat(),
        "total_risk_score": report.total_risk_score,
        "risk_level": report.risk_level,
        "vulnerabilities_count": len(report.vulnerabilities_data) if report.vulnerabilities_data else 0,
        "endpoints_analyzed": report.endpoints_analyzed
    }

    current_hash = blockchain_service.calculate_report_hash(current_data)
    return current_hash == report.report_hash