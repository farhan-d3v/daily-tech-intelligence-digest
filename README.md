# Daily Tech Intelligence Digest

A full-stack application that collects technology news, AI updates, and cybersecurity vulnerability information, processes articles using Google Gemini, stores them in PostgreSQL, and presents relevant intelligence through a dashboard.

## Features

- Collects technology news from The Hacker News and TechCrunch RSS feeds.
- Collects AI updates from OpenAI, Google DeepMind, and Google AI Blog RSS feeds.
- Collects vulnerability information from the NVD API and OSV.dev.
- Filters articles using a rolling 24-hour publication window.
- Prevents duplicate articles using URL and title checks.
- Stores normalized article information in PostgreSQL.
- Processes eligible technology news, AI updates, and vulnerability articles using Gemini.
- Generates AI summaries, subcategories, and importance scores.
- Displays a Top 5 dashboard and separate article sections.
- Allows users to add and remove technologies from a watchlist.
- Generates alerts when recent article content matches watched technologies.
- Allows users to mark alerts as read.
- Tracks data-source health, fetch status, and collection statistics.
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
| Technology news sources | The Hacker News, TechCrunch |
| AI update sources | OpenAI, Google DeepMind, Google AI Blog |
| Vulnerability sources | NVD API, OSV.dev |
| Scheduler | APScheduler |

## Architecture

```mermaid
flowchart TD
    A[Technology News RSS Feeds] --> D[Collectors]
    B[AI Update RSS Feeds] --> D
    C[NVD API and OSV.dev] --> D
    D --> E[24-Hour Filtering]
    E --> F[URL and Title Deduplication]
    F --> G[PostgreSQL Database]
    D --> H[Source Health Tracking]
    G --> I[Gemini AI Processing]
    I --> G
    G --> J[Watchlist Alert Generation]
    J --> G
    G --> K[FastAPI]
    K --> L[Next.js Dashboard]
    L --> M[Articles and Top 5]
    L --> N[Watchlist and Alerts]
    L --> O[Source Health]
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
3. Collect vulnerabilities from NVD.
4. Collect vulnerabilities from OSV.dev.
5. Process eligible articles using Gemini.
6. Generate watchlist alerts.

The scheduler starts automatically when FastAPI starts and stops when FastAPI shuts down.

Scheduler logs are written to:

```text
backend/logs/daily_scheduler.log
```

The scheduled workflow runs while the backend application is running.

## Watchlist and Alerts

Users can add technologies to the watchlist. The alert service checks recent articles against watched technology names and creates database alerts for matching articles.

The dashboard supports:

- Adding technologies.
- Removing technologies.
- Viewing generated alerts.
- Opening the original article.
- Marking alerts as read.

## Source Health Monitoring

The application records source-health information, including:

- Source name and category.
- Last checked time.
- Last successful fetch time.
- Latest publication time.
- Total fetched articles.
- Recent articles.
- Newly inserted articles.
- Fetch status and error messages.

This helps identify collection failures and monitor the reliability of external sources.

## Testing and Validation

The following checks were performed during development:

- Verified NVD API connectivity and vulnerability collection.
- Verified OSV.dev data access and vulnerability collection.
- Verified RSS source collection.
- Verified article deduplication during repeated collection runs.
- Verified Gemini article processing.
- Verified watchlist alert generation.
- Verified FastAPI startup and APScheduler registration.
- Executed the complete daily workflow three consecutive times manually on November 29, 2026. All three executions completed without task failures.

The three manual executions verify repeatability of the workflow. They are not evidence of three consecutive scheduled 8:00 AM executions.

## Current Scope and Limitations

- Watchlist matching uses technology names found in article text and metadata.
- Alerts are stored in PostgreSQL and displayed in the dashboard.
- External Slack, Telegram, and email notifications are not currently integrated.
- The application currently has no user authentication or separate per-user watchlists.
- The scheduled workflow runs only while the backend application is running.
- AI-generated summaries and classifications depend on the availability and response quality of the Gemini API.
- Vulnerability severity and CVSS information depend on the data supplied by the source.

## Security

- Keep the real `.env` file private.
- Never commit API keys or database passwords.
- Use `.env.example` as a configuration template.
- The backend `.gitignore` excludes environment files, virtual environments, Python cache files, and logs.
