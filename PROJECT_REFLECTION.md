# Project Reflection – Daily Tech Intelligence Digest

## 1. Project Overview

I developed a Daily Tech Intelligence Digest that collects technology news, AI updates, and cybersecurity vulnerability information from multiple sources.

The application filters recent articles, removes duplicates, stores the information in PostgreSQL, and uses the Gemini API to generate AI-powered summaries and insights. A Next.js dashboard allows users to explore the collected information.

## 2. What I Learned

During this project, I gained practical experience with:

- Building REST APIs using Python and FastAPI.
- Designing database models and managing data using PostgreSQL and SQLAlchemy.
- Collecting information from RSS feeds and external APIs.
- Processing and validating JSON responses.
- Integrating the Gemini API into a backend application.
- Building a dashboard using Next.js and Tailwind CSS.
- Scheduling automated tasks using APScheduler.
- Implementing duplicate detection and source health tracking.

## 3. Technical Challenges

Some of the challenges I encountered included:

- Handling different data formats from multiple sources.
- Filtering articles based on a rolling 24-hour time window.
- Preventing duplicate articles from being stored.
- Handling missing or inconsistent vulnerability information.
- Managing API failures and AI processing errors.
- Integrating multiple collectors into one scheduled workflow.

## 4. How I Addressed Them

I used common data-processing logic to normalize collected articles and implemented URL and title-based duplicate checks.

I used SQLAlchemy to manage database operations and added error handling to prevent one failed task from stopping the entire workflow.

For AI processing, I integrated Gemini and handled structured responses and processing failures.

I also implemented source health tracking to monitor collection status and scheduled the daily workflow for 8:00 AM Indian Standard Time.

## 5. Testing and Validation

I manually executed the complete daily workflow three consecutive times.

During these executions:

- Technology news collectors ran.
- AI update collectors ran.
- NVD and OSV.dev vulnerability collectors ran.
- AI article processing completed successfully.
- Watchlist alert generation completed successfully.
- Repeated runs did not insert duplicate records.

The three manual executions completed without task failures.

The scheduler configuration and startup were also verified. Actual execution at the scheduled 8:00 AM time has not yet been observed.

## 6. Current Limitations

- The application depends on external data sources and their availability.
- AI processing depends on Gemini API availability and usage limits.
- Watchlist alerts are currently generated inside the application.
- External email or push notifications are not implemented.
- The scheduler requires the backend application to remain running.

## 7. Future Improvements

If I continue developing this project, I would like to:

- Add user authentication and individual watchlists.
- Implement email notifications for important vulnerability alerts.
- Improve monitoring and logging.
- Add more filtering and search capabilities.
- Deploy the application for continuous availability.

## 8. Final Reflection

This project helped me understand how different parts of a real-world software application work together. I gained practical experience in backend development, database management, API integration, AI-powered processing, frontend development, and task scheduling.

The most valuable learning experience was integrating multiple external data sources into a single automated workflow while handling errors, duplicates, and inconsistent data.

Overall, this project improved my confidence in developing and integrating a complete full-stack application.