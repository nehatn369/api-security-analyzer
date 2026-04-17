# 🚀 API Security Analyzer - Quick Start Guide

## ⚡ 30-Second Quick Start

### Windows
```powershell
cd c:\Users\poorn\OneDrive\Documents\api_security_analyzer
.\quickstart.bat
```

### Linux/Mac
```bash
cd ~/Documents/api_security_analyzer
bash quickstart.sh
```

Then open: **http://localhost:5173**

---

## 📋 Complete Setup (Step by Step)

### Step 1: Backend Setup (Terminal 1)

```bash
# Navigate to backend
cd backend

# Copy environment file
cp .env.example .env
# OR on Windows:
# copy .env.example .env
```

**Edit `.env` file** - Add your API key:
```env
AI_MODEL=openai
OPENAI_API_KEY=sk-YOUR-KEY-HERE
```

Get your free API key:
- OpenAI: https://platform.openai.com/api-keys
- Anthropic: https://console.anthropic.com/

**Install dependencies:**
```bash
pip install -r requirements.txt
```

**Start backend server:**
```bash
python main.py
```

✅ You should see: `Uvicorn running on http://0.0.0.0:8000`

---

### Step 2: Frontend Setup (Terminal 2)

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

✅ You should see: `Local: http://localhost:5173/`

---

### Step 3: Access the Application

Open your browser and go to:
```
http://localhost:5173
```

🎉 You're all set! Start analyzing APIs!

---

## 🧪 Test Your Setup

### Test 1: Analyze a Public API
1. Go to "Analyzer" tab
2. Enter: `https://jsonplaceholder.typicode.com/posts`
3. Click "Start Analysis"
4. View results in Dashboard tab

### Test 2: Ask the AI Assistant
1. Go to "Chat Support" tab
2. Ask: "How do I prevent SQL injection?"
3. Get AI-powered security guidance

### Test 3: Export Report
1. After analysis, click "Export Report"
2. Save the JSON file
3. Review the security findings

---

## ⚙️ Configuration

### Backend Configuration (backend/.env)

| Setting | Default | Description |
|---------|---------|-------------|
| AI_MODEL | openai | AI provider: openai or anthropic |
| OPENAI_API_KEY | empty | Your OpenAI API key |
| ANTHROPIC_API_KEY | empty | Your Anthropic API key |
| SERVER_PORT | 8000 | Backend server port |
| SERVER_HOST | 0.0.0.0 | Server host |
| DEBUG | True | Debug mode (set False in production) |
| CORS_ORIGINS | localhost:5173 | Allowed frontend origins |
| API_TIMEOUT | 30 | API request timeout (seconds) |

### Frontend Configuration

Edit `frontend/vite.config.js` if you need to:
- Change frontend port (default: 5173)
- Modify API proxy settings
- Change build settings

---

## 🆘 Troubleshooting

### Problem: "Port 8000 already in use"
```bash
# Change port in backend/.env
SERVER_PORT=8001

# Or kill existing process
# Windows: netstat -ano | findstr :8000
# Linux: lsof -i :8000 | grep LISTEN
```

### Problem: Python not found
```bash
# Check Python installation
python --version

# Install from: https://www.python.org/downloads/
```

### Problem: Node.js not found
```bash
# Check Node installation
node --version

# Install from: https://nodejs.org/
```

### Problem: API key errors
```
- Verify API key is correct in .env
- Check API key has proper permissions
- Ensure API account has credits/quota
```

### Problem: CORS errors in browser console
```
- Check CORS_ORIGINS in backend/.env
- Include frontend URL: http://localhost:5173
- Restart backend server
```

---

## 📊 Project Features

### 🔍 Vulnerability Detection
- SQL Injection
- Cross-Site Scripting (XSS)
- Broken Authentication
- Security Misconfiguration
- And 6 more OWASP Top 10 vulnerabilities

### 🤖 AI Assistance
- Vulnerability explanations
- Secure code examples
- Developer chatbot
- Security best practices

### ⚡ Real-Time Analysis
- Instant vulnerability scanning
- Attack simulation
- Risk scoring (0-100)
- Security header validation

### 📄 Report Generation
- Export as JSON
- Detailed findings
- Remediation steps
- Security recommendations

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| README.md | Project overview |
| SETUP.md | Detailed setup guide |
| EXAMPLES.md | Usage examples |
| PROJECT_SUMMARY.md | Architecture overview |
| FILE_MANIFEST.md | File structure |
| .github/copilot-instructions.md | Development guidelines |

---

## 🎯 Common Tasks

### Analyze Your API
1. Analyzer → Enter API URL → Start Analysis → View Dashboard

### Get Fix Suggestions
1. Dashboard → Click "Get AI Explanation" on vulnerability

### Ask Security Questions
1. Chat Support → Type question → Get AI guidance

### Export Security Report
1. Dashboard → Click "Export Report" → Download JSON

---

## 🔐 Security Tips

✅ **Always:**
- Keep API keys in `.env` file
- Add `.env` to `.gitignore`
- Use HTTPS in production
- Never commit API keys to git

❌ **Never:**
- Hardcode API keys
- Commit `.env` to version control
- Share API keys publicly
- Run in production with DEBUG=True

---

## 📈 Next Steps

1. ✅ Complete setup (this guide)
2. 🔍 Analyze your first API
3. 📊 Review vulnerability report
4. 💬 Use AI to understand issues
5. 🔧 Fix vulnerabilities
6. ✅ Re-scan to verify improvements
7. 📈 Track security over time

---

## 💬 Support

Having issues? Check:
1. This quick start guide
2. SETUP.md for detailed instructions
3. EXAMPLES.md for usage patterns
4. Terminal output for error messages

---

## 🎊 You're Ready!

Your API Security Analyzer is now set up and ready to use!

Start by analyzing your APIs and improving their security. 🛡️

**Happy Secure Coding!**

---

*Last Updated: January 2024*
*Version: 1.0*
