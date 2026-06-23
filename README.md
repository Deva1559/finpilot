# FinPilot AI – Multi-Agent GenAI Stock Research & Investment Copilot

FinPilot AI is an enterprise-grade, AI-powered Stock Research Agent platform designed to help retail investors, students, and beginner traders make informed investment decisions using Generative AI, Multi-Agent Systems, RAG, Financial Analysis, News Intelligence, and Explainable AI.

## Architecture

*   **Frontend**: Next.js 15, React 19, Tailwind CSS, ShadCN UI, Recharts, Framer Motion
*   **Backend**: FastAPI, Python, PostgreSQL, Redis, Pinecone
*   **AI Engine**: CrewAI, LangChain, Gemini 2.5 Pro
*   **Deployment**: Docker, AWS EC2

## Core Features

1.  **AI Chat Research Assistant**: Conversational bot with RAG citations.
2.  **Company Analyzer**: Deep fundamental and technical analysis.
3.  **Financial Report Analyzer**: PDF upload and automated 10-K extraction using Pinecone RAG.
4.  **News Intelligence Engine**: Sentiment analysis of market-moving news.
5.  **Portfolio Analyzer**: CSV upload and risk diversification checks.
6.  **AI Education Mode**: "Explain like I'm 15" financial concepts.
7.  **Stock Comparison Engine**: Side-by-side multi-ticker comparison with an AI winner summary.
8.  **Stock Health Score**: Deterministic 0-100 score and letter grade from live fundamentals + sentiment.
9.  **Watchlist & JWT Auth**: Signup/login and per-user watchlists/chat history.

## Setup Instructions

### Local Development (Using Docker)

If you have Docker installed, the easiest way to run the entire stack is via Docker Compose:

```bash
docker-compose up --build
```
- Frontend will be available at: http://localhost:3000
- Backend API will be available at: http://localhost:8000
- API Documentation (Swagger) at: http://localhost:8000/docs

### Local Development (Without Docker)

You can run the frontend and backend separately for faster iterative development. The backend has been configured to use a local `SQLite` database out-of-the-box if Docker is not available.

#### Backend
```bash
cd backend
python -m venv venv
# On Windows
.\venv\Scripts\activate
# On Mac/Linux
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

Create a `.env` file in the `backend` directory with the following:

```env
GEMINI_API_KEY=your_gemini_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_ENV=your_pinecone_env
NEWS_API_KEY=your_news_api_key
JWT_SECRET_KEY=a_long_random_string
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440
```

## AWS Deployment

Use the provided `deploy.sh` script to set up Docker and launch the platform on an AWS EC2 Ubuntu instance.

```bash
chmod +x deploy.sh
./deploy.sh
```
