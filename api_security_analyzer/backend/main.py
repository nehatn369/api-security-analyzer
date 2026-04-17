"""
Main FastAPI application
"""

from fastapi import FastAPI, HTTPException, File, UploadFile, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse, StreamingResponse
import httpx
import json
from fpdf import FPDF
import io
from datetime import datetime
from typing import List, Optional
import asyncio
from sqlalchemy.orm import Session

from config import config
from models import (
    APIInput, SecurityAnalysisResult, Vulnerability,
    ChatSession, ChatMessage, RiskLevel, VulnerabilityType,
    APILogEntry, FixSuggestionRequest, ChatRequest
)
from vulnerabilities import VulnerabilityScanner, OWASPAnalyzer
from ai_engine import get_ai_engine
from attack_simulator import run_attack_simulation
from database import engine, get_db, Base
from crud import chat_crud, security_crud, audit_crud
from blockchain import blockchain_service

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="API Security Analyzer",
    description="AI-powered API security scanning and vulnerability detection",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
scanner = VulnerabilityScanner()
owasp_analyzer = OWASPAnalyzer()
ai_engine = get_ai_engine()

attack_signatures = {
    "SQL Injection": ["' or ", "1=1", "union select", "--", "drop table", "or 1=1"],
    "XSS": ["<script>", "onerror", "onload", "javascript:", "<img"],
    "Command Injection": ["; ls", "| cat", "`whoami`", "$(cat", "; ping"],
    "Path Traversal": ["../", "..\\", "%2e%2e%2f", "%2e%2e\\"],
    "XML External Entity": ["<!DOCTYPE", "ENTITY", "SYSTEM \"file://", "<!ENTITY"],
}

severity_scores = {
    "SQL Injection": 20,
    "XSS": 15,
    "Command Injection": 20,
    "Path Traversal": 15,
    "XML External Entity": 15,
    "Unknown": 5
}


def update_trust_score(db: Session, attack_type: str) -> None:
    """Update trust score based on attack severity"""
    penalty = severity_scores.get(attack_type, severity_scores["Unknown"])
    state = security_crud.get_security_state(db)
    new_score = max(0.0, state.trust_score - penalty)
    security_crud.update_security_state(db, trust_score=new_score, incident_count=state.incident_count + 1)


def detect_realtime_attack(db: Session, log_entry: APILogEntry) -> Optional[dict]:
    """Detect suspicious/malicious request patterns in real time"""
    combined = "".join([
        log_entry.path or "",
        " ".join([f"{k}={v}" for k, v in (log_entry.query_params or {}).items()]) if log_entry.query_params else "",
        str(log_entry.body or ""),
        " ".join([f"{k}={v}" for k, v in (log_entry.headers or {}).items()]) if log_entry.headers else ""
    ]).lower()

    for attack_type, patterns in attack_signatures.items():
        for pattern in patterns:
            if pattern in combined:
                return {
                    "attack_type": attack_type,
                    "pattern": pattern,
                    "description": f"Detected pattern '{pattern}' for {attack_type} in request",
                }
    return None


@app.get("/dashboard-state")
async def dashboard_state(db: Session = Depends(get_db)):
    """Get current security monitoring state"""
    state = security_crud.get_security_state(db)
    alerts = security_crud.get_alerts(db, limit=10)

    return {
        "trust_score": state.trust_score,
        "incident_count": state.incident_count,
        "alerts": [
            {
                "alert_id": alert.alert_id,
                "attack_type": alert.attack_type,
                "pattern": alert.pattern,
                "description": alert.description,
                "endpoint": alert.endpoint,
                "source_ip": alert.source_ip,
                "timestamp": alert.timestamp.isoformat(),
                "status": alert.status
            } for alert in alerts
        ],
        "last_updated": state.last_updated.isoformat() if state.last_updated else datetime.now().isoformat()
    }


@app.post("/ingest-request")
async def ingest_request(log_entry: APILogEntry, db: Session = Depends(get_db)):
    """Ingest API request logs for realtime monitoring"""
    detection = detect_realtime_attack(db, log_entry)

    if detection:
        alert_id = f"alert-{len(security_crud.get_alerts(db)) + 1}"
        alert_data = {
            "alert_id": alert_id,
            "attack_type": detection["attack_type"],
            "pattern": detection["pattern"],
            "description": detection["description"],
            "endpoint": log_entry.path,
            "source_ip": log_entry.source_ip,
            "timestamp": datetime.now().isoformat(),
            "status": "open"
        }
        alert = security_crud.create_alert(db, alert_data)
        update_trust_score(db, detection["attack_type"])

        state = security_crud.get_security_state(db)
        return {"status": "alert", "alert": alert_data, "security_state": {
            "trust_score": state.trust_score,
            "incident_count": state.incident_count,
            "last_updated": state.last_updated.isoformat()
        }}

    # Add to history
    security_crud.add_security_history(db, {
        "attack_type": "None",
        "new_score": security_crud.get_security_state(db).trust_score,
        "reason": "clean request"
    })

    state = security_crud.get_security_state(db)
    return {"status": "ok", "security_state": {
        "trust_score": state.trust_score,
        "incident_count": state.incident_count,
        "last_updated": state.last_updated.isoformat()
    }}


@app.post("/recommend-fix")
async def recommend_fix(request: FixSuggestionRequest):
    """Return AI-based remediation recommendations"""
    recommendations = {
        "SQL Injection": [
            "Use prepared statements and parameterized queries",
            "Validate and sanitize query parameters",
            "Use ORM methods rather than raw SQL"
        ],
        "XSS": [
            "Escape output in HTML templates",
            "Use Content Security Policy (CSP)",
            "Sanitize user-generated content"
        ],
        "Command Injection": [
            "Do not pass user input to shell commands",
            "Use safe APIs instead of system calls",
            "Validate and whitelist input values"
        ],
        "Path Traversal": [
            "Normalize and validate file paths",
            "Restrict access to allowed directories",
            "Convert relative paths to absolute safely"
        ],
        "XML External Entity": [
            "Disable external entities in XML parser",
            "Use JSON where possible",
            "Limit parsers to safe XML modes"
        ],
        "Unknown": [
            "Apply strict input validation",
            "Use security libraries for request filtering",
            "Monitor and alert on anomalies"
        ]
    }

    result = {
        "attack_type": request.attack_type,
        "endpoint": request.endpoint,
        "suggestions": recommendations.get(request.attack_type, recommendations["Unknown"]),
        "generated_at": datetime.now().isoformat()
    }

    return result


@app.get("/reset-security-state")
async def reset_security_state(db: Session = Depends(get_db)):
    """Reset monitoring state for testing"""
    security_crud.update_security_state(db, trust_score=100.0, incident_count=0)
    # Note: In production, you might want to archive alerts instead of deleting
    db.query(security_crud.Alert).delete()
    db.commit()

    state = security_crud.get_security_state(db)
    return {"status": "reset", "security_state": {
        "trust_score": state.trust_score,
        "incident_count": state.incident_count,
        "last_updated": state.last_updated.isoformat()
    }}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "API Security Analyzer",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.post("/analyze")
async def analyze_api(input_data: APIInput, db: Session = Depends(get_db)) -> SecurityAnalysisResult:
    """
    Analyze an API for vulnerabilities
    
    Accepts:
    - api_url: Direct URL to API
    - swagger_file_content: Raw Swagger/OpenAPI content
    - swagger_file_url: URL to Swagger file
    """
    
    try:
        vulnerabilities = []
        endpoints = []
        headers = {}
        
        # Get API endpoints and details
        if input_data.api_url:
            endpoints, headers = await fetch_api_info(input_data.api_url)
        elif input_data.swagger_file_content:
            endpoints, headers = parse_swagger(input_data.swagger_file_content)
        elif input_data.swagger_file_url:
            swagger_content = await fetch_swagger_file(input_data.swagger_file_url)
            endpoints, headers = parse_swagger(swagger_content)
        else:
            raise HTTPException(status_code=400, detail="Provide api_url, swagger_file_content, or swagger_file_url")
        
        # Run vulnerability scanner
        passed_checks = []
        
        # Check headers for security issues
        present_headers, header_vulns = scanner.check_headers(headers, getattr(input_data, 'api_type', 'public'))
        vulnerabilities.extend(header_vulns)
        passed_checks.extend(present_headers)

        # Check authentication
        auth_vulns = scanner.check_authentication(headers, endpoints, getattr(input_data, 'api_type', 'public'))
        vulnerabilities.extend(auth_vulns)
        
        # Run attack simulation if enabled
        if input_data.include_attack_simulation and endpoints:
            for endpoint in endpoints[:3]:  # Limit to first 3 endpoints
                attack_results = await run_attack_simulation(endpoint)
                for result in attack_results:
                    if result.is_vulnerable:
                        vulnerabilities.append(Vulnerability(
                            type=VulnerabilityType.SQL_INJECTION,
                            severity=RiskLevel.HIGH,
                            score=result.response_status,
                            description=f"Attack simulation detected vulnerability: {result.attack_type}",
                            affected_endpoint=endpoint,
                            remediation=result.remediation,
                            owasp_category="A03:2021 – Injection"
                        ))
        
        # OWASP Analysis
        if endpoints:
            owasp_results = owasp_analyzer.analyze("", headers)
        
        # Calculate overall risk score
        if vulnerabilities:
            risk_scores = [v.score for v in vulnerabilities]
            total_risk_score = sum(risk_scores) / len(risk_scores)
        else:
            total_risk_score = 0.0
        
        # Determine risk level
        if total_risk_score >= 80:
            risk_level = RiskLevel.CRITICAL
        elif total_risk_score >= 60:
            risk_level = RiskLevel.HIGH
        elif total_risk_score >= 40:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.LOW
        
        # Generate recommendations using AI
        recommendations = generate_recommendations(vulnerabilities)
        
        result = SecurityAnalysisResult(
            api_url=input_data.api_url or "swagger_import",
            analysis_timestamp=datetime.now().isoformat(),
            total_risk_score=min(total_risk_score, 100.0),
            risk_level=risk_level,
            vulnerabilities=vulnerabilities,
            passed_checks=passed_checks,
            endpoints_analyzed=len(endpoints),
            recommendations=recommendations,
            security_headers=headers
        )
        
        # Save to database and blockchain
        audit_crud.create_analysis_report(db, result)
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/explain-vulnerability")
async def explain_vulnerability(vulnerability: Vulnerability) -> dict:
    """Get AI explanation for a vulnerability"""
    
    try:
        explanation = ai_engine.explain_vulnerability(vulnerability)
        fix_code = ai_engine.generate_fix_code(vulnerability)
        
        return {
            "vulnerability_type": vulnerability.type,
            "explanation": explanation,
            "fix_code_example": fix_code,
            "generated_at": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Explanation generation failed: {str(e)}")


@app.post("/generate-report")
async def generate_report(analysis_result: SecurityAnalysisResult, format: str = "json"):
    """Generate comprehensive security report"""
    
    try:
        if format.lower() == "pdf":
            # Generate PDF and return as binary response
            pdf_bytes = await generate_pdf_report(analysis_result)
            
            # Return as file response
            return StreamingResponse(
                io.BytesIO(pdf_bytes),
                media_type="application/pdf",
                headers={"Content-Disposition": f"attachment; filename=security-report-{int(datetime.now().timestamp())}.pdf"}
            )
        
        # Default JSON response
        report = {
            "title": "API Security Analysis Report",
            "generated_at": datetime.now().isoformat(),
            "api_url": analysis_result.api_url,
            "summary": {
                "risk_score": analysis_result.total_risk_score,
                "risk_level": analysis_result.risk_level,
                "vulnerabilities_found": len(analysis_result.vulnerabilities),
                "endpoints_analyzed": analysis_result.endpoints_analyzed
            },
            "vulnerabilities": [
                {
                    "type": v.type,
                    "severity": v.severity,
                    "score": v.score,
                    "description": v.description,
                    "endpoint": v.affected_endpoint,
                    "owasp_category": v.owasp_category,
                    "remediation": v.remediation
                }
                for v in analysis_result.vulnerabilities
            ],
            "recommendations": analysis_result.recommendations,
            "security_headers": analysis_result.security_headers
        }
        
        return report
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")


async def generate_pdf_report(analysis_result: SecurityAnalysisResult) -> bytes:
    """Generate PDF security report and return as bytes"""
    
    class PDFReport(FPDF):
        def header(self):
            self.set_font('Arial', 'B', 16)
            self.cell(0, 10, 'API Security Analysis Report', 0, 1, 'C')
            self.ln(10)
            
        def footer(self):
            self.set_y(-15)
            self.set_font('Arial', 'I', 8)
            self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')
    
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_font('Arial', '', 12)
    
    # Title and basic info
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, f'API: {analysis_result.api_url}', 0, 1)
    pdf.cell(0, 10, f'Analysis Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 0, 1)
    pdf.ln(10)
    
    # Executive Summary
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'EXECUTIVE SUMMARY', 0, 1)
    pdf.set_font('Arial', '', 11)
    pdf.cell(0, 8, f'Overall Risk Score: {analysis_result.total_risk_score:.1f}/100', 0, 1)
    pdf.cell(0, 8, f'Risk Level: {analysis_result.risk_level}', 0, 1)
    pdf.cell(0, 8, f'Vulnerabilities Found: {len(analysis_result.vulnerabilities)}', 0, 1)
    pdf.cell(0, 8, f'Endpoints Analyzed: {analysis_result.endpoints_analyzed}', 0, 1)
    pdf.ln(5)
    
    # Recommendations
    if analysis_result.recommendations:
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'RECOMMENDATIONS', 0, 1)
        pdf.set_font('Arial', '', 11)
        for rec in analysis_result.recommendations[:5]:  # Limit to top 5
            pdf.multi_cell(0, 6, f'- {rec}')
        pdf.ln(5)
    
    # Vulnerabilities Section
    if analysis_result.vulnerabilities:
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'DETECTED VULNERABILITIES', 0, 1)
        pdf.ln(5)
        
        for i, vuln in enumerate(analysis_result.vulnerabilities, 1):
            pdf.set_font('Arial', 'B', 11)
            pdf.cell(0, 8, f'{i}. {vuln.type} (Severity: {vuln.severity})', 0, 1)
            pdf.set_font('Arial', '', 10)
            pdf.multi_cell(0, 5, f'Description: {vuln.description}')
            if vuln.affected_endpoint:
                pdf.cell(0, 5, f'Affected Endpoint: {vuln.affected_endpoint}', 0, 1)
            if vuln.owasp_category:
                pdf.cell(0, 5, f'OWASP Category: {vuln.owasp_category.replace(chr(8211), "-")}', 0, 1)
            if vuln.remediation:
                pdf.multi_cell(0, 5, f'Remediation: {vuln.remediation}')
            pdf.ln(3)
    
    # Security Headers
    if analysis_result.security_headers:
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'SECURITY HEADERS ANALYSIS', 0, 1)
        pdf.set_font('Arial', '', 11)
        for header, value in list(analysis_result.security_headers.items())[:10]:  # Limit headers
            pdf.cell(0, 6, f'{header}: {str(value)[:50]}...', 0, 1)
    
    # Generate PDF bytes
    pdf_data = pdf.output()  # Get PDF as string (in FPDF 1.7.2)
    
    # Convert to bytes if needed
    if isinstance(pdf_data, str):
        pdf_bytes = pdf_data.encode('latin-1')
    else:
        pdf_bytes = pdf_data
    
    return pdf_bytes


# Helper functions

async def fetch_api_info(api_url: str) -> tuple:
    """Fetch API information and headers"""
    try:
        async with httpx.AsyncClient(timeout=config.API_TIMEOUT) as client:
            response = await client.get(api_url)
            headers = dict(response.headers)
            
            # Try to extract endpoints from response
            endpoints = [api_url]
            
            return endpoints, headers
    except Exception as e:
        return [api_url], {}


async def fetch_swagger_file(swagger_url: str) -> str:
    """Fetch Swagger/OpenAPI file"""
    try:
        async with httpx.AsyncClient(timeout=config.API_TIMEOUT) as client:
            response = await client.get(swagger_url)
            return response.text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch Swagger file: {str(e)}")


def parse_swagger(swagger_content: str) -> tuple:
    """Parse Swagger/OpenAPI file to extract endpoints"""
    try:
        swagger = json.loads(swagger_content)
        
        endpoints = []
        headers = {}
        
        # Extract endpoints from paths
        if "paths" in swagger:
            for path in swagger["paths"].keys():
                if "host" in swagger:
                    endpoint = f"{swagger.get('schemes', ['http'])[0]}://{swagger['host']}{path}"
                else:
                    endpoint = path
                endpoints.append(endpoint)
        
        return endpoints, headers
    
    except Exception as e:
        return [], {}


def generate_recommendations(vulnerabilities: List[Vulnerability]) -> List[str]:
    """Generate prioritized recommendations"""
    
    recommendations = []
    
    if not vulnerabilities:
        return ["API appears secure. Continue regular security assessments."]
    
    # Group by severity
    critical = [v for v in vulnerabilities if v.severity == RiskLevel.CRITICAL]
    high = [v for v in vulnerabilities if v.severity == RiskLevel.HIGH]
    medium = [v for v in vulnerabilities if v.severity == RiskLevel.MEDIUM]
    
    if critical:
        recommendations.append(f"URGENT: Address {len(critical)} critical vulnerabilities immediately")
    
    if high:
        recommendations.append(f"Priority: Fix {len(high)} high-severity issues within 48 hours")
    
    if medium:
        recommendations.append(f"Planned: Address {len(medium)} medium-severity issues in next sprint")
    
    recommendations.append("Implement regular security testing and penetration testing")
    recommendations.append("Enable security monitoring and logging")
    recommendations.append("Conduct security training for development team")
    
    return recommendations


def generate_session_id() -> str:
    """Generate unique session ID"""
    import uuid
    return str(uuid.uuid4())


@app.get("/reports")
async def get_reports(limit: int = 10, db: Session = Depends(get_db)) -> List[dict]:
    """Get recent analysis reports"""
    try:
        reports = audit_crud.get_analysis_reports(db, limit)
        return [
            {
                "id": report.id,
                "api_url": report.api_url,
                "analysis_timestamp": report.analysis_timestamp.isoformat(),
                "total_risk_score": report.total_risk_score,
                "risk_level": report.risk_level,
                "endpoints_analyzed": report.endpoints_analyzed,
                "report_hash": report.report_hash,
                "blockchain_tx_hash": report.blockchain_tx_hash,
                "vulnerabilities_count": len(report.vulnerabilities_data) if report.vulnerabilities_data else 0
            } for report in reports
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get reports: {str(e)}")


@app.get("/reports/{report_id}/verify")
async def verify_report(report_id: int, db: Session = Depends(get_db)) -> dict:
    """Verify report integrity using blockchain"""
    try:
        is_integrity_ok = audit_crud.verify_report_integrity(db, report_id)
        report = db.query(audit_crud.AnalysisReport).filter(audit_crud.AnalysisReport.id == report_id).first()

        return {
            "report_id": report_id,
            "integrity_verified": is_integrity_ok,
            "report_hash": report.report_hash if report else None,
            "blockchain_tx_hash": report.blockchain_tx_hash if report else None,
            "verification_timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Verification failed: {str(e)}")


@app.post("/chat")
async def chat_with_ai(request: ChatRequest, db: Session = Depends(get_db)) -> dict:
    """Chat with AI assistant for developer guidance"""
    try:
        session_id = request.session_id or generate_session_id()

        # Get or create chat session
        session = chat_crud.get_chat_session(db, session_id)
        if not session:
            session = chat_crud.create_chat_session(db, ChatSession(session_id=session_id))

        # Add user message
        chat_crud.add_chat_message(db, session_id, ChatMessage(
            role="user",
            content=request.message
        ))

        # Get AI response
        context = ""
        if request.context:
            context = f"Context: {request.context.description} ({request.context.type})"

        ai_response = ai_engine.chat(request.message, context)

        # Add AI response
        chat_crud.add_chat_message(db, session_id, ChatMessage(
            role="assistant",
            content=ai_response
        ))

        return {
            "session_id": session_id,
            "response": ai_response,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@app.get("/chat/history/{session_id}")
async def get_chat_history(session_id: str, db: Session = Depends(get_db)) -> dict:
    """Get chat history for a session"""
    try:
        messages = chat_crud.get_chat_messages(db, session_id)
        return {
            "session_id": session_id,
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat() if msg.timestamp else None
                } for msg in messages
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chat history: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.SERVER_HOST, port=config.SERVER_PORT)
