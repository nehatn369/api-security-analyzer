"""
Vulnerability detection rules and patterns for OWASP Top 10
"""

import re
from typing import List, Dict, Tuple
from models import Vulnerability, RiskLevel, VulnerabilityType

class VulnerabilityScanner:
    """Rule-based vulnerability scanner"""
    
    def __init__(self):
        self.sql_injection_patterns = [
            r"(\bOR\b|\bAND\b)\s*1\s*=\s*1",
            r"('\s*OR\s*'1'\s*=\s*'1)",
            r"(--|\#|\/\*)",
            r"(;.*DROP|;.*DELETE|;.*UPDATE)",
        ]
        
        self.xss_patterns = [
            r"<script[^>]*>.*?</script>",
            r"on\w+\s*=\s*['\"]?javascript:",
            r"<iframe[^>]*>",
            r"<svg[^>]*>",
        ]
        
        self.command_injection_patterns = [
            r"(\||`|&&|;|\$\()",
            r"(cat|ls|rm|chmod|whoami)",
        ]
    
    def scan_response(self, response_text: str, endpoint: str) -> List[Vulnerability]:
        """Scan API response for vulnerabilities"""
        vulnerabilities = []
        
        # Check for SQL Injection vulnerability indicators
        if self._check_sql_injection(response_text):
            vulnerabilities.append(Vulnerability(
                type=VulnerabilityType.SQL_INJECTION,
                severity=RiskLevel.HIGH,
                score=85.0,
                description="API appears vulnerable to SQL Injection attacks",
                affected_endpoint=endpoint,
                remediation="Use parameterized queries and ORM libraries. Implement input validation and prepared statements.",
                owasp_category="A03:2021 – Injection",
                example_attack="' OR '1'='1"
            ))
        
        # Check for XSS vulnerability indicators
        if self._check_xss(response_text):
            vulnerabilities.append(Vulnerability(
                type=VulnerabilityType.XSS,
                severity=RiskLevel.HIGH,
                score=80.0,
                description="API appears vulnerable to XSS attacks",
                affected_endpoint=endpoint,
                remediation="Implement output encoding, Content Security Policy (CSP), and input validation.",
                owasp_category="A07:2021 – Cross-Site Scripting (XSS)",
                example_attack="<script>alert('XSS')</script>"
            ))
        
        return vulnerabilities
    
    def _check_sql_injection(self, text: str) -> bool:
        """Check for SQL injection patterns"""
        for pattern in self.sql_injection_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    def _check_xss(self, text: str) -> bool:
        """Check for XSS patterns"""
        for pattern in self.xss_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    def check_headers(self, headers: Dict[str, str], api_type: str = "public") -> Tuple[List[str], List[Vulnerability]]:
        """Check for security headers, context-aware for API type"""
        vulnerabilities = []
        present_headers = []
        # Only require strict headers for browser-facing APIs
        if api_type == "browser":
            required_headers = {
                "Strict-Transport-Security": "Missing HSTS header - no HTTPS enforcement",
                "X-Content-Type-Options": "Missing X-Content-Type-Options - vulnerable to MIME sniffing",
                "X-Frame-Options": "Missing X-Frame-Options - vulnerable to Clickjacking",
                "X-XSS-Protection": "Missing X-XSS-Protection header",
                "Content-Security-Policy": "Missing CSP header - vulnerable to XSS",
            }
            for header, issue in required_headers.items():
                if header in headers:
                    present_headers.append(header)
                else:
                    vulnerabilities.append(Vulnerability(
                        type=VulnerabilityType.WEAK_HEADERS,
                        severity=RiskLevel.MEDIUM,
                        score=60.0,
                        description=issue,
                        affected_endpoint="Global",
                        remediation=f"Add '{header}' to HTTP response headers",
                        owasp_category="A01:2021 – Broken Access Control"
                    ))
        return present_headers, vulnerabilities
    
    def check_authentication(self, headers: Dict[str, str], endpoints: List[str], api_type: str = "public") -> List[Vulnerability]:
        """Check for authentication vulnerabilities, context-aware for API type"""
        vulnerabilities = []
        has_auth = any("authorization" in h.lower() for h in headers.keys())
        # Only require authentication for internal or browser APIs
        if api_type in ("internal", "browser") and not has_auth and endpoints:
            vulnerabilities.append(Vulnerability(
                type=VulnerabilityType.BROKEN_AUTH,
                severity=RiskLevel.CRITICAL,
                score=95.0,
                description="API endpoints appear to lack authentication headers",
                affected_endpoint="Multiple endpoints",
                remediation="Implement proper authentication (OAuth2, JWT, API Keys) for all protected endpoints",
                owasp_category="A01:2021 – Broken Access Control"
            ))
        return vulnerabilities

class OWASPAnalyzer:
    """OWASP Top 10 compliance analyzer"""
    
    OWASP_CATEGORIES = {
        "A01": "Broken Access Control",
        "A02": "Cryptographic Failures",
        "A03": "Injection",
        "A04": "Insecure Design",
        "A05": "Security Misconfiguration",
        "A06": "Vulnerable and Outdated Components",
        "A07": "Identification and Authentication Failures",
        "A08": "Software and Data Integrity Failures",
        "A09": "Logging and Monitoring Failures",
        "A10": "Server-Side Request Forgery (SSRF)",
    }
    
    def analyze(self, response_text: str, headers: Dict[str, str]) -> Dict[str, bool]:
        """Analyze OWASP compliance"""
        results = {}
        
        for category, name in self.OWASP_CATEGORIES.items():
            results[category] = self._check_category(category, response_text, headers)
        
        return results
    
    def _check_category(self, category: str, response_text: str, headers: Dict[str, str]) -> bool:
        """Check specific OWASP category"""
        # Simplified implementation - can be expanded
        if category == "A03":  # Injection
            return not any(pattern in response_text.lower() for pattern in ["error", "exception", "sql"])
        elif category == "A05":  # Security Misconfiguration
            return "Content-Security-Policy" in headers
        elif category == "A07":  # Authentication
            return "authorization" in str(headers).lower()
        
        return True
