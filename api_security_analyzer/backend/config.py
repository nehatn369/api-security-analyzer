import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration settings for API Security Analyzer"""
    
    # AI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    AI_MODEL = os.getenv("AI_MODEL", "openai")
    
    # Server Configuration
    SERVER_PORT = int(os.getenv("SERVER_PORT", 8000))
    SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    # Database Configuration
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./security_analyzer.db")
    
    # CORS Configuration (allow all origins for local development)
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
    
    # API Configuration
    API_TIMEOUT = int(os.getenv("API_TIMEOUT", 30))
    
    # Blockchain Configuration
    BLOCKCHAIN_RPC_URL = os.getenv("BLOCKCHAIN_RPC_URL", "https://polygon-rpc.com/")
    BLOCKCHAIN_CONTRACT_ADDRESS = os.getenv("BLOCKCHAIN_CONTRACT_ADDRESS", "")
    BLOCKCHAIN_PRIVATE_KEY = os.getenv("BLOCKCHAIN_PRIVATE_KEY", "")
    
    # Security Standards
    OWASP_CHECKS = {
        "injection": True,
        "broken_auth": True,
        "sensitive_data": True,
        "xxe": True,
        "broken_access": True,
        "security_misc": True,
        "xss": True,
        "deserialization": True,
        "components": True,
        "logging": True,
    }

config = Config()
