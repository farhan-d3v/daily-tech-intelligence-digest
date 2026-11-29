# Daily Tech Intelligence Digest

A full-stack application that collects technology news, AI updates, and cybersecurity vulnerability information, processes articles, stores them in PostgreSQL, and presents relevant intelligence through a dashboard.

## Features

- Collects technology news from The Hacker News and TechCrunch RSS feeds.
- Collects AI updates from OpenAI and Google DeepMind RSS feeds.
- Collects vulnerability information from the NVD API.
- Filters articles by a rolling 24-hour window.
- Prevents duplicate articles using unique URLs.
- Processes vulnerability articles using the Gemini API.
- Stores article summaries, categories, and importance scores.
- Displays a Top 5 dashboard and separate article sections.
- Allows users to add and remove technologies from a watchlist.
- Generates alerts when recent article content matches watched technologies.
- Allows users to mark alerts as read.
- Runs a scheduled daily workflow at 8:00 AM Asia/Kolkata.
- Records scheduler activity in rotating log files.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Next.js, React, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| AI processing | Google Gemini API |
| Data sources | RSS feeds, NVD API |
| Scheduler | APScheduler |

## Architecture

```mermaid
flowchart TD
    A[RSS Feeds] --> B[Collectors]
    C[NVD API] --> B
    B --> D[24-Hour Filtering and Deduplication]
    D --> E[PostgreSQL Database]
    E --> F[Gemini Article Processing]
    F --> E
    E --> G[Watchlist Alert Generation]
    G --> E
    E --> H[FastAPI]
    H --> I[Next.js Dashboard]
    I --> J[Articles]
    I --> K[Watchlist]
    I --> L[Alerts]
```

## Project Structure

```text
daily-tech-digest/
├── backend/
│   ├── app/
│   │   ├── collectors/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── scheduler/
│   │   └── services/
│   ├── logs/
│   ├── .env.example
│   ├── requirements.txt
│   └── create_tables.py
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
└── README.md
```

## Requirements

- Python 3.13
- Node.js 20 or later
- PostgreSQL
- Google Gemini API key

## Backend Setup

Open a terminal and navigate to the backend:

```powershell
cd backend
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create the environment configuration:

```powershell
Copy-Item .env.example .env
```

Update `.env` with your PostgreSQL credentials and Gemini API key.

Create the PostgreSQL database before continuing. Then create the application tables:

```powershell
python create_tables.py
```

Start the backend:

```powershell
uvicorn app.main:app --reload
```

Backend URL: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:3000`

## Scheduled Workflow

The backend scheduler runs the following tasks daily at 8:00 AM Asia/Kolkata:

1. Collect technology news.
2. Collect AI updates.
3. Collect vulnerability information.
4. Process eligible articles using AI.
5. Generate watchlist alerts.

Scheduler logs are written to:

```text
backend/logs/daily_scheduler.log
```

The scheduler runs while the FastAPI application is running.

## Watchlist and Alerts

Users can add technologies to the watchlist. The alert service checks recent articles against watched technology names and creates database alerts for matching articles.

The dashboard supports:

- Adding technologies.
- Removing technologies.
- Viewing generated alerts.
- Opening the original article.
- Marking alerts as read.

## Current Scope and Limitations

- AI article processing currently focuses on vulnerability articles.
- Watchlist matching uses technology names found in article text and metadata.
- Alerts are stored in PostgreSQL and displayed in the dashboard.
- External Slack, Telegram, and email notifications are not currently integrated.
- The application currently has no user authentication or separate per-user watchlists.
- The scheduled workflow runs only while the backend application is running.

## Security

- Keep the real `.env` file private.
- Never commit API keys or database passwords.
- Use `.env.example` as a configuration template.
- The backend `.gitignore` excludes environment files, virtual environments, Python cache files, and logs.
