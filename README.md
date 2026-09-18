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
- OpenAI, Gemini, & Nvidia NIM API integration

---

## 📋 Prerequisites

Before you begin, ensure you have the following installed on your machine:
- **Python 3.10+** (for the backend)
- **Node.js 18+ & npm** (for the frontend)
- **PowerShell** (for running the setup scripts on Windows)

---

## 🚀 Getting Started Locally (The Easy Way)

We have included automated PowerShell scripts to easily run the project locally without opening multiple terminals.

### 1. Configure Environment Variables
Before starting the servers for the first time, you must configure your `.env` files.
- Copy `backend/.env.example` to `backend/.env`
- Copy `frontend/.env.example` to `frontend/.env` (if applicable)

*Note: You do not need real Google or GitHub Client IDs for local development. If you leave the placeholders as they are, LogiSycript will automatically mock the OAuth login flow so you can develop and test without registering an app!*

### 2. Start Both Servers
Open a PowerShell terminal in the root directory of the project and run:
```powershell
.\start.ps1
```
This script will automatically:
- Activate the Python virtual environment and start the **FastAPI Backend on port 8000**.
- Start the **Vite React Frontend on port 5173**.

Both servers will launch in separate windows. 
You can now visit the frontend at `http://localhost:5173` and the backend API documentation at `http://127.0.0.1:8000/docs`.

### 3. Run Backend Tests
To ensure the backend logic and database are functioning correctly, you can run the automated test suite:
```powershell
.\test.ps1
```
This script automatically configures the `PYTHONPATH` and runs `pytest`.

---

## 🌟 Features Overview

1. **Authentication**: JWT-based email/password login and seamless OAuth (Google/GitHub) with local mocking support.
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
