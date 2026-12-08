# Notes App – CI/CD with Jenkins, Docker and Selenium

CSC336 Assignment 3 · Fareena Noor (SP23-BAI-012)

## Application
A simple web application built with Python Flask. Users type a note and click **Add Note**; the note is stored in a
PostgreSQL database and listed on the home page. A `/health` endpoint reports whether the app can reach the database.

| Part | Technology |
|---|---|
| Web application | Python 3.12, Flask, Gunicorn (port 5000) |
| Database Server | PostgreSQL 16 (separate container) |
| Linting | flake8 |
| Testing | Selenium 4 + pytest, headless Chromium, JUnit XML report |
| CI/CD | Jenkins Declarative Pipeline, GitHub Webhook, Email Extension |

## Repository layout
```
app/              Flask app, requirements.txt, Dockerfile
selenium-tests/   Selenium test cases, requirements.txt, Dockerfile
Jenkinsfile       CI/CD pipeline (5 stages)
.flake8           Linting rules
```

## Pipeline stages
1. **Code Linting** – fetch code from GitHub, run flake8, archive `flake8-report.txt`
2. **Code Build** – install dependencies, compile the code, verify imports
3. **Containerized Deployment** – build the app image, run PostgreSQL and the app in separate containers on the
   `notes-net` network, verify `http://localhost:5000/health`
4. **Containerized Selenium Testing** – build the test image, run 3 Selenium tests in a container, save
   `test-reports/report.xml` (JUnit XML), publish and archive it
5. **Email Notification** – send build number, status and build URL with `report.xml` attached, on success and failure
