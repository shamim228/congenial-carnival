# Internal Service Request Tracking System (Flask)

## Overview
Simple web application for submitting and tracking internal IT service requests.

## Features
- Submit IT requests (name, department, category, description).
- Admin view to list and update requests.
- SQLite database (SQLAlchemy).
- Departments JSON served by an API endpoint and fetched dynamically (demonstrates API integration).
- Default status set to "Pending".
- Automatically updates status to "Resolved" when marked so.
- Basic admin authentication (username/password in config).

## Files
- app.py - main Flask application
- models.py - SQLAlchemy models
- templates/ - HTML templates (Jinja2)
- static/style.css - basic styles
- requirements.txt - Python dependencies

## Setup (local)
1. Clone or extract the project folder.
2. (Optional) Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux / macOS
   venv\Scripts\activate    # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Initialize database and run:
   ```bash
   export FLASK_APP=app.py
   flask run
   ```
   On Windows (PowerShell):
   ```powershell
   $env:FLASK_APP = "app.py"
   flask run
   ```
5. Open your browser at `http://127.0.0.1:5000`

## Admin login
- Default admin credentials are set in `app.py` config:
  - Username: admin
  - Password: adminpass
Change these before submitting to a real environment.

## Email / External integration
This project demonstrates a small API integration by exposing `/api/departments` (JSON) and fetching it from the frontend.
Optionally you can wire a real email service (SendGrid, Mailgun). The `send_email_notification` function in `app.py` prints to console by default.

## Repository / Submission
- Create a GitHub repo and push the entire project folder.
- Include your full name, years of experience, and repository link in the submission email as required.

## Notes
- This project uses SQLite for simplicity. For production use PostgreSQL or MySQL.
