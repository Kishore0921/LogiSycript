# LogiSycript 🚀

> **Master the Logic of Syntax**
> LogiSycript is a modern, AI-powered Coding Mentor and Code Analysis Platform. 
> Built as a production-ready SaaS application.

---

## 🛠️ Tech Stack

### Frontend
- React.js with Vite
- Tailwind CSS (v4)
- React Router DOM
- Axios for API requests
- Monaco Editor for code input
- Recharts for learning analytics
- Lucide React for icons
- Framer Motion & CSS Animations

### Backend
- FastAPI (Python)
- SQLAlchemy ORM
- SQLite Database (easily upgradeable to PostgreSQL)
- JWT Authentication & OAuth2 (Google/GitHub)
- Passlib (Bcrypt) for password hashing
- OpenAI & Gemini API integration

### Deployment
- Configured for Render (`render.yaml` & `Procfile`)

---

## 🚀 Getting Started Locally

### 1. Backend Setup

Open a terminal and navigate to the backend folder:
```bash
cd backend

# Create a virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Or (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the FastAPI server
uvicorn app.main:app --reload
```
The backend will run at `http://localhost:8000`.

### 2. Frontend Setup

Open another terminal and navigate to the frontend folder:
```bash
cd frontend

# Install dependencies
npm install

# Start the Vite development server
npm run dev
```
The frontend will run at `http://localhost:5173`.

---

## 🔑 Environment Variables

### Backend (`backend/.env`)
Copy `backend/.env.example` to `backend/.env` and update the values:
- `SECRET_KEY`: Generate a secure random string
- `OPENAI_API_KEY`: Your OpenAI API key
- `GEMINI_API_KEY`: Your Gemini API key (optional)
- `AI_PROVIDER`: "openai" or "gemini"
- `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET`: For Google OAuth
- `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET`: For GitHub OAuth

### Frontend (`frontend/.env`)
Copy `frontend/.env.example` to `frontend/.env` and update:
- `VITE_API_URL`: Backend URL (defaults to `http://localhost:8000`)
- `VITE_GOOGLE_CLIENT_ID`: Your Google Client ID
- `VITE_GITHUB_CLIENT_ID`: Your GitHub Client ID

---

## 🌟 Features Overview

1. **Authentication**: JWT-based email/password login and seamless OAuth (Google/GitHub).
2. **Dashboard**: Unified view of your learning stats, streaks, recent activity, and active micro-challenges.
3. **Code Mentor**: Ask programming questions and get structured responses (explanations, examples, complexities) using Socratic methods.
4. **Bug Vault**: Paste code for AI analysis. Receives a score (0-100), syntax/logic error breakdowns, debugged code, and optimization suggestions.
5. **Adaptive Challenges**: If your Bug Vault score is ≤ 65, LogiSycript auto-generates a micro-challenge tailored to your weakest concept.
6. **Learning Analytics**: Visual charts tracking your topics, mistake patterns, and score improvement trends.
7. **History**: Searchable history of all past questions and analyses.
8. **Profile**: Manage your personal information and security settings.

---

## 🚢 Deployment (Render)

This project includes a `render.yaml` file for easy deployment as a Blueprint on Render.

1. Push this repository to GitHub.
2. Go to [Render Dashboard](https://dashboard.render.com).
3. Click **New** -> **Blueprint**.
4. Connect the repository.
5. Render will automatically detect the backend (Web Service) and frontend (Static Site) and deploy them.

Enjoy mastering the logic of syntax! 🚀
