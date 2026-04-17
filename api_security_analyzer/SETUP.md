# API Security Analyzer - Setup Guide

## 🎯 Project Components Overview

### Backend Architecture

**FastAPI Application** with the following layers:

1. **Input Layer** (`models.py`)
   - Pydantic data models for request/response validation
   - Supports API URL, Swagger files, and OpenAPI specifications

2. **Security Scanning Layer** (`vulnerabilities.py`)
   - Rule-based vulnerability detection
   - OWASP Top 10 compliance checks
   - Security header validation
   - Authentication checking

3. **Attack Simulation Layer** (`attack_simulator.py`)
   - Generates real-world attack payloads
   - SQL Injection, XSS, Command Injection, etc.
   - Response analysis and vulnerability detection

4. **AI Intelligence Layer** (`ai_engine.py`)
   - OpenAI GPT integration
   - Anthropic Claude integration
   - Vulnerability explanation generation
   - Secure code example generation
   - Developer chatbot support

5. **API Endpoints** (`main.py`)
   - `/analyze` - Main vulnerability scanning
   - `/explain-vulnerability` - AI explanations
   - `/chat` - Developer assistance
   - `/generate-report` - Security report export

### Frontend Architecture

**Vue 3 + Vite** dashboard with three main views:

1. **AnalyzerView.vue**
   - API URL input form
   - Swagger/OpenAPI file upload
   - Scan configuration options
   - Real-time analysis status

2. **DashboardView.vue**
   - Risk score visualization
   - Vulnerability list with severity badges
   - Security header validation results
   - Actionable remediation suggestions
   - Report export functionality

3. **ChatView.vue**
   - Real-time chat interface
   - Context-aware security guidance
   - Session management
   - Conversation history

## 📋 Prerequisites

- **Python**: 3.8 or higher
- **Node.js**: 16 or higher
- **npm**: 7 or higher
- **API Keys**: OpenAI or Anthropic (optional but recommended)

## 🚀 Installation Steps

### Step 1: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Copy environment template
cp .env.example .env

# Edit .env file with your settings
# IMPORTANT: Add your OpenAI or Anthropic API key
```

**.env Configuration:**
```env
# Choose one: openai or anthropic
AI_MODEL=openai

# Get from https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-...

# Get from https://console.anthropic.com/
ANTHROPIC_API_KEY=sk-ant-...

# Server settings
SERVER_PORT=8000
SERVER_HOST=0.0.0.0
DEBUG=True

# Frontend URLs
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

```bash
# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "import fastapi; print('FastAPI installed')"
```

### Step 2: Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Verify installation
npm list vue
```

## 🏃 Running the Application

### Option 1: Using Quick Start Script (Recommended)

**Windows:**
```bash
.\quickstart.bat
```

**Linux/Mac:**
```bash
bash quickstart.sh
```

### Option 2: Manual Startup

**Terminal 1 - Backend Server:**
```bash
cd backend
python main.py

# You should see:
# INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Terminal 2 - Frontend Dev Server:**
```bash
cd frontend
npm run dev

# You should see:
# VITE v5.0.0  ready in XXX ms
# ➜  Local:   http://localhost:5173/
```

### Access the Application

Open your web browser and navigate to:
```
http://localhost:5173
```

## ✅ Verification Checklist

- [ ] Backend running on `http://localhost:8000`
- [ ] Frontend running on `http://localhost:5173`
- [ ] API keys configured in `backend/.env`
- [ ] No CORS errors in browser console
- [ ] Can input API URL in Analyzer view
- [ ] Can see dashboard after analysis

## 🧪 Testing the Application

### Test Scenario 1: Basic API Analysis

1. Open the application
2. Enter a test API URL: `https://jsonplaceholder.typicode.com/posts/1`
3. Click "Start Analysis"
4. View results in Dashboard

### Test Scenario 2: Swagger File Analysis

1. Go to Analyzer view
2. Switch to "Swagger File" tab
3. Paste sample Swagger JSON
4. Run analysis

### Test Scenario 3: AI Chatbot

1. Go to Chat Support tab
2. Ask a security question: "How do I prevent SQL injection?"
3. Receive AI-powered guidance

## 📝 Common Issues & Solutions

### Issue: Python not found
```bash
# Check Python installation
python --version

# If not found, install from python.org
```

### Issue: Port 8000 already in use
```bash
# Use different port
export SERVER_PORT=8001
python main.py

# Or kill existing process
# Windows: netstat -ano | findstr :8000
# Linux: lsof -i :8000
```

### Issue: CORS errors
- Verify `CORS_ORIGINS` in `.env`
- Clear browser cache
- Restart both frontend and backend

### Issue: AI responses not working
- Verify API key in `.env`
- Check API key has correct permissions
- Ensure API is not rate-limited

## 🔒 Security Recommendations

1. **Keep API Keys Secret**
   - Never commit `.env` to version control
   - Use `.gitignore` to exclude sensitive files

2. **Run in Development Mode**
   - Set `DEBUG=True` for development only
   - Set `DEBUG=False` for production

3. **Network Security**
   - Use HTTPS in production
   - Implement rate limiting
   - Add authentication to dashboard

4. **Data Privacy**
   - Don't analyze real production API data
   - Clear cache regularly
   - Implement data retention policies

## 📚 API Documentation

### /analyze Endpoint

**Request:**
```json
{
  "api_url": "https://api.example.com",
  "deep_scan": false,
  "include_attack_simulation": true
}
```

**Response:**
```json
{
  "api_url": "https://api.example.com",
  "total_risk_score": 75.5,
  "risk_level": "High",
  "vulnerabilities": [
    {
      "type": "SQL Injection",
      "severity": "High",
      "score": 85.0,
      "description": "...",
      "remediation": "..."
    }
  ],
  "recommendations": ["..."],
  "security_headers": {}
}
```

## 🎓 Learning Resources

- [OWASP Top 10 API Security](https://owasp.org/www-project-api-security/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Vue 3 Guide](https://v3.vuejs.org/guide/)
- [RESTful API Security Best Practices](https://cheatsheetseries.owasp.org/cheatsheets/REST_Assessment_Cheat_Sheet.html)

## 🤝 Support

For issues or questions:
1. Check this guide first
2. Review application logs
3. Open an issue on GitHub
4. Contact the development team

## 📅 Next Steps

1. Configure your API keys
2. Start the application
3. Run test scans
4. Explore vulnerability details
5. Use AI explanations to understand issues
6. Implement fixes in your API
7. Re-scan to verify improvements

---

Happy secure coding! 🛡️
