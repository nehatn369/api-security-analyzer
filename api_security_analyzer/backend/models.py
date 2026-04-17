from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum

class RiskLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"

class VulnerabilityType(str, Enum):
    SQL_INJECTION = "SQL Injection"
    XSS = "Cross-Site Scripting"
    BROKEN_AUTH = "Broken Authentication"
    WEAK_HEADERS = "Weak Security Headers"
    MISSING_TLS = "Missing TLS/SSL"
    RATE_LIMITING = "Missing Rate Limiting"
    CORS_MISCONFIGURATION = "CORS Misconfiguration"
    XXLJSON_BOMB = "JSON Bomb"
    PATH_TRAVERSAL = "Path Traversal"
    COMMAND_INJECTION = "Command Injection"

class Vulnerability(BaseModel):
    """Represents a detected vulnerability"""
    type: VulnerabilityType
    severity: RiskLevel
    score: float  # 0-100
    description: str
    affected_endpoint: str
    remediation: str
    owasp_category: str
    example_attack: Optional[str] = None

class SecurityAnalysisResult(BaseModel):
    """Complete security analysis result"""
    api_url: str
    analysis_timestamp: str
    total_risk_score: float  # 0-100
    risk_level: RiskLevel
    vulnerabilities: List[Vulnerability]
    passed_checks: List[str]
    endpoints_analyzed: int
    recommendations: List[str]
    security_headers: Dict[str, Any]

class APIInput(BaseModel):
    """User input for API analysis"""
    api_url: Optional[str] = None
    swagger_file_content: Optional[str] = None
    swagger_file_url: Optional[str] = None
    deep_scan: bool = False
    include_attack_simulation: bool = True
    api_type: str = "public"  # 'public', 'internal', 'browser'

class ChatMessage(BaseModel):
    """AI Chatbot message"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[str] = None

class ChatSession(BaseModel):
    """Chat session for developer guidance"""
    session_id: str
    vulnerability_context: Optional[Vulnerability] = None
    messages: List[ChatMessage] = []
    created_at: str

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    context: Optional[Vulnerability] = None

class AttackSimulationPayload(BaseModel):
    """Payload for attack simulation"""
    attack_type: str
    endpoint: str
    method: str
    payload: str
    headers: Dict[str, str] = {}

class AttackSimulationResult(BaseModel):
    """Result of attack simulation"""
    attack_type: str
    endpoint: str
    response_status: int
    response_time: float
    is_vulnerable: bool
    response_snippet: str
    remediation: str

class SeverityConfig(BaseModel):
    """Severity configuration for custom risk assessment"""
    weights: Dict[str, float]
    thresholds: Dict[str, float]

class APILogEntry(BaseModel):
    """Represents a single API request for real-time monitoring"""
    method: str
    path: str
    query_params: Optional[Dict[str, str]] = {}
    headers: Optional[Dict[str, str]] = {}
    body: Optional[Any] = None
    source_ip: Optional[str] = None
    timestamp: Optional[str] = None

class FixSuggestionRequest(BaseModel):
    """Request payload for generating fix recommendation"""
    attack_type: str
    endpoint: Optional[str] = None
    description: Optional[str] = None

