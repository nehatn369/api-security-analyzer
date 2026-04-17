# API Security Analyzer

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Vue 3](https://img.shields.io/badge/vue-3-green.svg)](https://vuejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-red.svg)](https://fastapi.tiangolo.com/)

An AI-powered API security defense system that continuously monitors API calls, detects live attacks, updates security trust score in real time, and alerts administrators with actionable remediation guidance.

## 🚀 Key Features for Government API Security

- **Real-time API Attack Detection**: Continuous monitoring of incoming requests for SQLi, XSS, path traversal and command injection patterns.
- **Instant Admin Alerts**: Alarm notifications for suspicious activity and attack signatures.
- **Dynamic Trust Score**: Live score starts at 100 and adjusts immediately when risks are detected.
- **AI-based Fix Suggestions**: Endpoint recommendations with guided remediation for each attack type.
- **Government-focused Threat Model**: Designed for sensitive citizen data APIs and public infrastructure.
- **Report Generation**: Export detailed incident and security insights in JSON/PDF.
- **Legacy OWASP Scanning**: Existing static API analysis and simulation engine remains available.

## 💡 Problem Statement

With the rapid digitization of government services, APIs are widely used to manage sensitive citizen data such as identity records, public services, and welfare systems. However, these APIs are often targeted by attackers, and traditional security tools only detect vulnerabilities after deployment without monitoring real-time threats.

## 🚀 Proposed Solution

Our project introduces an AI-powered system that continuously monitors government APIs, detects suspicious or malicious activities in real time, and alerts administrators immediately while dynamically updating a security trust score.

## 🛠️ Tech Stack

- **OWASP Top 10 Detection**: Comprehensive scanning for the most critical API security vulnerabilities
- **Real-World Attack Simulation**: Generate and test actual attack payloads against your APIs
- **AI-Powered Explanations**: Get detailed explanations and fix suggestions from AI models
- **Interactive Dashboard**: Modern Vue 3 interface with real-time vulnerability visualization
- **Risk Scoring**: Automated risk assessment with scores from 0-100
- **Developer Chatbot**: AI assistant for security questions and guidance
- **Report Generation**: Export detailed security reports in multiple formats (JSON/PDF)
- **Swagger/OpenAPI Support**: Analyze APIs from URL or uploaded specification files

## 🛠️ Tech Stack

### Backend
- **Python 3.10+** - Core language
- **FastAPI** - High-performance async web framework
- **Pydantic** - Data validation and serialization
- **httpx** - Async HTTP client for API testing
- **OpenAI/Anthropic** - AI integration for explanations
- **FPDF** - PDF report generation
- **Uvicorn** - ASGI server

### Frontend
- **Vue 3** - Progressive JavaScript framework
- **Vite** - Fast build tool and dev server
- **Axios** - HTTP client for API communication
- **Chart.js** - Data visualization for vulnerability charts

## 📋 Prerequisites

- Python 3.10 or higher
- Node.js 18+ and npm
- OpenAI API key (optional, for AI features)

## 🚀 Quick Start

### 1. Clone and Setup
```bash
git clone <repository-url>
cd api-security-analyzer
```

### 2. Backend Setup
```bash
cd backend
python -m pip install -r requirements.txt
```

### 3. Frontend Setup
```bash
cd ../frontend
npm install
```

### 4. Configure API Key (Optional)
Edit `backend/.env` and add your OpenAI or Anthropic API key:
```env
OPENAI_API_KEY=your_api_key_here
# OR
ANTHROPIC_API_KEY=your_api_key_here
```

### 5. Start the Application
```bash
# Backend (Terminal 1)
cd backend
python main.py

# Frontend (Terminal 2)
cd frontend
npm run dev
```

### 6. Access the Application
Open your browser and navigate to: **http://localhost:5173**

## 📖 Usage

### Scanning an API

1. Navigate to the **Analyzer** tab
2. Enter your API URL or upload a Swagger/OpenAPI specification file
3. Click **"Scan API"**
4. View detected vulnerabilities with risk scores
5. Click on any vulnerability for AI-powered explanations and fix suggestions

### Using the Chatbot

1. Go to the **Chat** tab
2. Ask questions about API security, vulnerabilities, or best practices
3. Get AI-powered responses with code examples and recommendations

### Generating Reports

1. After scanning, click **"📄 Export as JSON"** or **"📕 Export as PDF"**
2. Choose your preferred format:
   - **JSON**: Detailed structured data for programmatic use
   - **PDF**: Professional formatted report for documentation/sharing
3. The file will automatically download to your browser

## 🔍 Supported Vulnerabilities

The scanner detects the following OWASP Top 10 API vulnerabilities:

- **A01:2021 - Broken Object Level Authorization (BOLA)**
- **A02:2021 - Broken Authentication**
- **A03:2021 - Broken Object Property Level Authorization (BOPLA)**
- **A04:2021 - Unrestricted Resource Consumption**
- **A05:2021 - Broken Function Level Authorization (BFLA)**
- **A06:2021 - Unrestricted Access to Sensitive Business Flows**
- **A07:2021 - Server Side Request Forgery (SSRF)**
- **A08:2021 - Security Misconfiguration**
- **A09:2021 - Improper Inventory Management**
- **A10:2021 - Unsafe Consumption of APIs**

## 🏗️ Project Structure

```
api-security-analyzer/
├── backend/                 # FastAPI backend
│   ├── main.py             # Main FastAPI application
│   ├── vulnerabilities.py  # Vulnerability detection engine
│   ├── attack_simulator.py # Attack payload generation
│   ├── ai_engine.py        # AI integration (OpenAI/Anthropic)
│   ├── models.py           # Pydantic data models
│   ├── config.py           # Configuration management
│   └── requirements.txt    # Python dependencies
├── frontend/               # Vue 3 frontend
│   ├── src/
│   │   ├── App.vue         # Main application component
│   │   ├── views/          # Page components
│   │   │   ├── AnalyzerView.vue
│   │   │   ├── DashboardView.vue
│   │   │   └── ChatView.vue
│   │   └── services/       # API communication
│   │       └── api.js
│   ├── package.json        # Node dependencies
│   └── vite.config.js      # Vite configuration
├── docs/                   # Documentation
├── .github/                # GitHub Actions and templates
└── *.md                    # Documentation files
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the `backend/` directory:

```env
# AI Provider Configuration (choose one)
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# Application Settings
DEBUG=true
HOST=0.0.0.0
PORT=8000

# Security Settings
MAX_REQUEST_SIZE=1048576  # 1MB
TIMEOUT=30
```

### Frontend Configuration

The frontend automatically connects to the backend API. To change the API endpoint, modify `frontend/src/services/api.js`:

```javascript
const API_BASE_URL = 'http://localhost:8000'; // Change this if needed
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 Development

### Running Tests
```bash
# Backend tests
cd backend
python -m pytest

# Frontend tests
cd frontend
npm run test
```

### Code Quality
```bash
# Backend linting
cd backend
flake8 .
black .

# Frontend linting
cd frontend
npm run lint
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/) for vulnerability definitions
- [FastAPI](https://fastapi.tiangolo.com/) for the excellent web framework
- [Vue.js](https://vuejs.org/) for the progressive frontend framework
- [OpenAI](https://openai.com/) and [Anthropic](https://anthropic.com/) for AI capabilities

## 📞 Support

If you have any questions or need help:

- 📧 Email: support@apisecurityanalyzer.com
- 🐛 Issues: [GitHub Issues](https://github.com/your-repo/issues)
- 📖 Documentation: [Complete Guide](COMPLETE_GUIDE.md)

---

**Happy API Security Testing! 🔒✨**