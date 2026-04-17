"""
AI Engine for vulnerability explanation and fix suggestions
Supports OpenAI and Anthropic APIs
"""

import os
from typing import Optional, List
from config import config
from models import Vulnerability, ChatSession, ChatMessage

class AIEngine:
    """Base AI Engine class"""
    
    def __init__(self):
        self.model = config.AI_MODEL
        self.api_key = self._get_api_key()
    
    def _get_api_key(self) -> str:
        """Get appropriate API key based on model selection"""
        if self.model == "anthropic":
            return config.ANTHROPIC_API_KEY
        return config.OPENAI_API_KEY
    
    def explain_vulnerability(self, vulnerability: Vulnerability) -> str:
        """Generate AI explanation for vulnerability"""
        prompt = f"""
        Provide a detailed technical explanation for the following security vulnerability:
        
        Type: {vulnerability.type}
        Severity: {vulnerability.severity}
        Description: {vulnerability.description}
        Affected Endpoint: {vulnerability.affected_endpoint}
        OWASP Category: {vulnerability.owasp_category}
        Example Attack: {vulnerability.example_attack}
        
        Please explain:
        1. What is this vulnerability?
        2. How can attackers exploit it?
        3. What are the real-world impacts?
        4. What's the fix for this issue?
        """
        
        return self._call_ai(prompt)
    
    def generate_fix_code(self, vulnerability: Vulnerability, language: str = "python") -> str:
        """Generate secure code examples for fixing vulnerability"""
        prompt = f"""
        Generate a secure code example in {language} to fix the following vulnerability:
        
        Type: {vulnerability.type}
        Description: {vulnerability.description}
        Remediation: {vulnerability.remediation}
        
        Provide:
        1. Vulnerable code (what NOT to do)
        2. Secure code (the proper fix)
        3. Brief explanation of why the fix works
        """
        
        return self._call_ai(prompt)
    
    def chat_guidance(self, message: str, context: Optional[Vulnerability] = None) -> str:
        """Provide AI chatbot guidance to developers"""
        context_str = ""
        if context:
            context_str = f"Context - Current vulnerability: {context.type} - {context.description}"
        
        prompt = f"""
        You are a security expert helping developers fix API vulnerabilities.
        {context_str}
        
        Developer question: {message}
        
        Provide practical, actionable security guidance.
        """
        
        return self._call_ai(prompt)
    
    def risk_assessment(self, vulnerabilities: List[Vulnerability]) -> tuple:
        """AI-powered risk assessment"""
        prompt = f"""
        Analyze the following vulnerabilities and provide a risk assessment:
        
        {chr(10).join([f"- {v.type}: {v.severity}" for v in vulnerabilities])}
        
        Return:
        1. Overall risk score (0-100)
        2. Top 3 immediate actions
        3. Long-term security strategy
        """
        
        analysis = self._call_ai(prompt)
        return analysis, self._calculate_risk_score(vulnerabilities)
    
    def _calculate_risk_score(self, vulnerabilities: List[Vulnerability]) -> float:
        """Calculate overall risk score"""
        if not vulnerabilities:
            return 0.0
        
        severity_scores = {
            "Critical": 100,
            "High": 80,
            "Medium": 50,
            "Low": 20
        }
        
        total_score = sum(v.score for v in vulnerabilities)
        avg_score = total_score / len(vulnerabilities) if vulnerabilities else 0
        
        return min(avg_score, 100.0)
    
    def _call_ai(self, prompt: str) -> str:
        """Call AI API - to be implemented in subclasses"""
        raise NotImplementedError("Subclasses must implement _call_ai method")


class OpenAIEngine(AIEngine):
    """OpenAI-powered AI Engine"""
    
    def __init__(self):
        super().__init__()
        try:
            import openai
            openai.api_key = self.api_key
            self.client = openai.OpenAI(api_key=self.api_key)
        except ImportError:
            print("Warning: OpenAI not installed")
    
    def _call_ai(self, prompt: str) -> str:
        """Call OpenAI API"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a security expert for API vulnerability analysis."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error calling OpenAI API: {str(e)}"


class AnthropicEngine(AIEngine):
    """Anthropic-powered AI Engine"""
    
    def __init__(self):
        super().__init__()
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=self.api_key)
        except ImportError:
            print("Warning: Anthropic not installed")
    
    def _call_ai(self, prompt: str) -> str:
        """Call Anthropic API"""
        try:
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.content[0].text
        except Exception as e:
            return f"Error calling Anthropic API: {str(e)}"


def get_ai_engine() -> AIEngine:
    """Factory function to get appropriate AI engine"""
    if config.AI_MODEL == "anthropic":
        return AnthropicEngine()
    return OpenAIEngine()
