#!/usr/bin/env python3

"""
Test script for database and blockchain integration
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import engine, Base
from models_db import chat, security, audit
from crud import chat_crud, security_crud, audit_crud
from blockchain import blockchain_service
from models import SecurityAnalysisResult, Vulnerability, RiskLevel, VulnerabilityType

def test_database():
    """Test database operations"""
    print("Testing database integration...")

    # Create tables
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created")

    # Test security state
    from sqlalchemy.orm import sessionmaker
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    try:
        # Clear existing data for testing
        db.query(security.Alert).delete()
        db.query(audit.AnalysisReport).delete()
        db.commit()

        # Test security state CRUD
        state = security_crud.get_security_state(db)
        print(f"✓ Security state initialized: trust_score={state.trust_score}")

        # Test alert creation
        import time
        alert_id = f"test-alert-{int(time.time())}"
        alert = security_crud.create_alert(db, {
            "alert_id": alert_id,
            "attack_type": "SQL Injection",
            "pattern": "' OR 1=1",
            "description": "Test SQL injection detected",
            "endpoint": "/api/test",
            "source_ip": "127.0.0.1",
            "timestamp": "2024-01-01T00:00:00Z",
            "status": "open"
        })
        print(f"✓ Alert created: {alert.alert_id}")

        # Test analysis report creation
        test_result = SecurityAnalysisResult(
            api_url="https://test-api.com",
            analysis_timestamp="2024-01-01T00:00:00Z",
            total_risk_score=25.0,
            risk_level=RiskLevel.LOW,
            vulnerabilities=[
                Vulnerability(
                    type=VulnerabilityType.SQL_INJECTION,
                    severity=RiskLevel.MEDIUM,
                    score=25.0,
                    description="Test vulnerability",
                    affected_endpoint="/api/vulnerable",
                    remediation="Use prepared statements",
                    owasp_category="A03:2021 – Injection"
                )
            ],
            passed_checks=["HTTPS enabled", "CORS configured"],
            endpoints_analyzed=5,
            recommendations=["Implement input validation"],
            security_headers={"Content-Security-Policy": "default-src 'self'"}
        )

        report = audit_crud.create_analysis_report(db, test_result)
        print(f"✓ Analysis report created: {report.id}")

        # Test blockchain hash calculation
        hash_value = blockchain_service.calculate_report_hash({
            "api_url": "https://test-api.com",
            "analysis_timestamp": "2024-01-01T00:00:00Z",
            "total_risk_score": 25.0,
            "risk_level": "Low",
            "vulnerabilities_count": 1,
            "endpoints_analyzed": 5
        })
        print(f"✓ Report hash calculated: {hash_value[:16]}...")

        print("✓ All database and blockchain tests passed!")

    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False
    finally:
        db.close()

    return True

if __name__ == "__main__":
    success = test_database()
    sys.exit(0 if success else 1)