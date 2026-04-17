# Copilot Instructions for API Security Analyzer

## Project Overview
- **Type**: Full-stack web application
- **Backend**: Python FastAPI (API security scanning engine)
- **Frontend**: Vue 3 + Vite (security dashboard)
- **Purpose**: AI-powered API vulnerability detection and analysis

## Backend Development

### Key Modules
1. **main.py** - FastAPI application with core endpoints
2. **vulnerabilities.py** - Rule-based vulnerability scanner
3. **attack_simulator.py** - Real-world attack payload generation
4. **ai_engine.py** - OpenAI/Anthropic integration
5. **models.py** - Pydantic data models
6. **config.py** - Configuration management

### Common Tasks
- Adding new vulnerability detection rules
- Integrating additional AI models
- Implementing new attack patterns
- Enhancing risk scoring algorithm

### Backend Startup
```bash
cd backend
pip install -r requirements.txt
python main.py
```

## Frontend Development

### Key Views
1. **AnalyzerView.vue** - API input form
2. **DashboardView.vue** - Vulnerability results
3. **ChatView.vue** - AI chatbot interface

### Common Tasks
- Adding new dashboard components
- Styling improvements
- API integration testing
- Report generation features

### Frontend Startup
```bash
cd frontend
npm install
npm run dev
```

## API Integration Points

### Core Endpoints
- `POST /analyze` - Trigger security scan
- `POST /explain-vulnerability` - Get AI explanation
- `POST /chat` - Chat with AI assistant
- `POST /generate-report` - Export findings

## Configuration
- Backend: `backend/.env` (copy from `.env.example`)
- Frontend: `frontend/vite.config.js`

## Important Guidelines
- Always validate user input on both frontend and backend
- Use OWASP standards for vulnerability classification
- Implement proper error handling and logging
- Test attack simulations in controlled environments
- Keep API keys secure in environment variables

## Next Steps
1. Install dependencies (backend + frontend)
2. Configure API keys in `.env`
3. Start backend server on port 8000
4. Start frontend dev server on port 5173
5. Access dashboard at http://localhost:5173
