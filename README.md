Sumbong: A Safe and Secure Way to Report School Incidents
​Sumbong is a web-based school incident reporting and campus safety platform built with Django and PostgreSQL (Supabase). It provides students with a confidential, structured way to report bullying, harassment, safety hazards, and campus incidents, while giving authorized Faculty/Staff, Security Personnel, and System Administrators an auditable workflow to review, track, and resolve reports.
​Implemented Features
​Increment 1: Account & Role-Based Access Control (Standard Features)
​User Registration & Authentication: Custom user model (accounts.CustomUser) supporting institutional ID numbers, email validation, login, and logout.
​Role-Based Access Control (RBAC): Dedicated role routing and permission enforcement for Student, Faculty / Staff, Security Personnel, and System Administrator.
​Role-Based Dashboards & Profile Management: Tailored dashboards per role and editable user profiles.
​Increment 2: Incident Reporting & Review Management (Core Feature Vertical Slice)
​Incident Submission (Create): Students can file detailed incident reports specifying title, active category, campus location, date/time, urgency level (Low, Medium, High, Critical), a detailed narrative (minimum 20 characters), an optional anonymous reporting toggle, and optional evidence file uploads (JPG, JPEG, PNG, or PDF up to 10 MB).
​Report Tracking & Review Queue (Read): Students can view and track the status of their own filed reports (Submitted, Under Review, Escalated, Resolved, Dismissed). Faculty, Security, and Admin roles access a centralized review queue with status and urgency filters.
​Report Editing & Staff Review Updates (Update): Students can edit their own reports while they are still active (not locked as Resolved or Dismissed). Reviewers can update report status, urgency, assigned staff member, and response notes.
​Report Withdrawal / Deletion (Delete): Students can withdraw/delete their own reports while still in Submitted status; System Administrators retain full administrative management.
​Privacy & Business Rule Enforcement: Masks reporter identities as Anonymous in non-admin review views when anonymous reporting is selected, while preserving database audit links.
​Tech Stack
​Backend: Python 3, Django 5.x
​Database: PostgreSQL (Supabase)
​Frontend: Django Templates, Bootstrap 5 (CDN)
​Media / File Handling: Django FileField (Pillow for image handling)


## Setup Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/delosreyesedvard12-art/Sumbong-De-los-Reyes-Edvard-Antony-G8.git
   cd Sumbong-De-los-Reyes-Edvard-Antony-G8
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows (Command Prompt/PowerShell):
   venv\Scripts\activate
   # Windows (Git Bash):
   source venv/Scripts/activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   npm install
   ```

4. **Configure environment variables**
   Copy `.env.example` to `.env` and fill in your own values (Django secret key and your Supabase PostgreSQL credentials).
   ```bash
   cp .env.example .env
   ```

5. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Start the development server**
   ```bash
   python manage.py runserver
   ```
   Open http://127.0.0.1:8000/ in your browser.

## Running the Tests

Activate your virtual environment and make sure `.env` is configured, then run:

```bash
python manage.py test
```

## Running the Tests

Activate your virtual environment and make sure `.env` is configured, then run:

```bash
python manage.py test
```

## Deployment

**Deployment Link:** https://sumbong.onrender.com

The free instance sleeps when unused, so the first load can take up to a minute.

### Test Accounts

| Role | Username | Password |
|---|---|---|
| System Administrator | Admin1 | <password> |
| Student | Edvard_Antony | <password> |
| Faculty / Staff | Hynes | <password> |
| Security Personnel | Guard1 | <password> |

### Deployment Steps

1. Merged `develop` into `main` (Render deploys from `main`).
2. Created a PostgreSQL database on Supabase and copied its session pooler connection string.
3. In Render, created a Web Service from the GitHub repo, branch `main`, Python 3, Free instance.
4. Set the build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
5. Set the start command: `gunicorn sumbong_project.wsgi:application`
6. Added the environment variables `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` (with `https://`) and `DATABASE_URL`.
7. Deployed, opened the site over HTTPS, and tested login, the incident feature and the custom 404 page.