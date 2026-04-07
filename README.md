# Pulse Check

A production-ready task automation platform built with **FastAPI** and **Python**. Create automation tasks, schedule them with intervals or cron expressions, and receive email alerts when tasks fail.

## Features

- JWT Authentication (register, login, secure endpoints)
- 3 task types: HTTP Ping, Weather Fetch, Cleanup
- Two scheduling modes: Interval (every N seconds) or Cron expression (`0 9 * * 1-5`)
- Automatic background execution via APScheduler
- Email alerts on task failure (supports multiple recipients)
- Execution history and stats dashboard
- Built-in web UI at `/`
- Interactive API docs at `/docs`

## Tech Stack

- **FastAPI** — Python web framework
- **SQLAlchemy** — ORM
- **Alembic** — Database migrations
- **APScheduler** — Background task scheduling
- **SQLite** (local) / **PostgreSQL** (production)
- **smtplib** — Email alerts

---

## Running Locally (New Device)

### 1. Prerequisites

Make sure you have **Python 3.10+** installed:
```bash
python --version
```

### 2. Clone or Copy the Project

If copying the folder, make sure it contains:
```
automation-manager/
├── app/
├── migrations/
├── static/
├── requirements.txt
├── .env
└── README.md
```

### 3. Create Virtual Environment

**Windows:**
```powershell
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root (copy `.env.example` if available):

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_FROM=your@gmail.com
SECRET_KEY=any-long-random-string
```

> **Gmail App Password:** Go to Google Account → Security → 2-Step Verification → App Passwords → Generate one for "Mail"

### 6. Run Database Migrations

```bash
alembic upgrade head
```

### 7. Start the Server

```bash
uvicorn app.main:app --reload
```

Open your browser at:
- **UI:** `http://127.0.0.1:8000`
- **API Docs:** `http://127.0.0.1:8000/docs`

---

## Uploading to GitHub

### First Time

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOURUSERNAME/automation-manager.git
git push -u origin main
```

### After Making Changes

```bash
git add .
git commit -m "describe your change"
git push
```

> **Note:** `.env` is in `.gitignore` and will NOT be pushed to GitHub. Keep your credentials safe.

---

## Deploying to Railway (Production)

### 1. Create Account

Go to [railway.app](https://railway.app) and sign up with GitHub.

### 2. New Project

- Click **New Project**
- Select **Deploy from GitHub repo**
- Choose your `automation-manager` repository

### 3. Add PostgreSQL

- Inside your project click **+ Add Plugin**
- Select **PostgreSQL**
- Railway automatically injects `DATABASE_URL` into your app

### 4. Set Environment Variables

Go to your web service → **Variables** tab → add:

| Key | Value |
|---|---|
| `SMTP_HOST` | `smtp.gmail.com` |
| `SMTP_PORT` | `587` |
| `SMTP_USER` | `your@gmail.com` |
| `SMTP_PASSWORD` | `your app password` |
| `SMTP_FROM` | `your@gmail.com` |
| `SECRET_KEY` | any long random string |

> `DATABASE_URL` is injected automatically by Railway — do not add it manually.

### 5. Set Build & Start Commands

Go to **Settings** → **Deploy**:

- **Build command:**
```
pip install -r requirements.txt && alembic upgrade head
```

- **Start command:**
```
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### 6. Deploy

Railway will build and deploy automatically. You'll get a live URL like:
```
https://automation-manager.up.railway.app
```

Every time you push to GitHub, Railway redeploys automatically.

---

## Task Types

| Type | What it does | Requires |
|---|---|---|
| `http_ping` | Pings a URL, logs status code and response time | Target URL |
| `weather_fetch` | Fetches live weather for Dhaka from open-meteo API | Nothing |
| `cleanup` | Simulates a cleanup job | Nothing |

## Scheduling

| Mode | Example | Meaning |
|---|---|---|
| Interval | `300` seconds | Run every 5 minutes |
| Cron | `0 9 * * 1-5` | Run at 9am every weekday |
| Cron | `* * * * *` | Run every minute |
| Cron | `0 0 * * *` | Run every day at midnight |

## Alert Emails

Set `alert_email` on a task to receive an email when it fails.  
Supports multiple recipients separated by commas:
```
alice@company.com, bob@company.com, manager@company.com
```

---

## Health Check

```
GET /health
```
Returns `{"status": "ok"}` — useful for uptime monitors.
