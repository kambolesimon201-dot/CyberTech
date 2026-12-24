# Cyber Tech

A Django-powered learning platform for practical IT courses. Learners can create accounts, enroll in courses, access lesson content, save private study notes, and track completion. The public site also includes a searchable horizontal catalog, course video previews, scroll reveals, parallax, magnetic buttons, and a persistent light/dark theme. Motion adapts to reduced-motion preferences and the custom cursor is limited to mouse/trackpad users. Staff can manage courses, lesson materials, and enrollments in Django admin. The database is a local SQLite file at `db.sqlite3`, which Django supports directly and keeps simple to back up.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/> for the home page, <http://127.0.0.1:8000/services/> to browse and enroll in courses, <http://127.0.0.1:8000/contact/> to send a message, and <http://127.0.0.1:8000/admin/> to manage courses, contact messages, and enrollments. Always run `python manage.py migrate` before starting the server; the migrations create the database tables and starter courses.

## Database

This project uses SQLite, a reliable file-based database included with Python and supported natively by Django. The database is stored in `db.sqlite3` in the project folder; run migrations to create or update its schema. Back up that file regularly, and keep it out of source control. Microsoft Access is also file-based, but Django has no built-in Access backend; SQLite is the simpler and better-supported fit for this Django app. For a larger production deployment with many concurrent users, move to a managed PostgreSQL database later.

## Email setup

Enrollment confirmations are sent directly to the learner's account email after signup or enrollment. Configure SMTP to deliver messages to real inboxes; without SMTP settings, Django uses its local development console backend and the email is not delivered externally.

```bash
export EMAIL_HOST="smtp.example.com"
export EMAIL_PORT="587"
export EMAIL_HOST_USER="your-smtp-user"
export EMAIL_HOST_PASSWORD="your-smtp-password"
export EMAIL_USE_TLS="1"
export EMAIL_FROM="Cyber Tech <learn@your-domain.example>"
export CONTACT_EMAIL="support@your-domain.example"
export PUBLIC_SITE_URL="https://your-domain.example"
```

Use the credentials and sender address supplied by your email provider. Do not commit credentials to source control. Contact form messages are saved in Django admin; email notifications are sent to `CONTACT_EMAIL` when it is configured. Add a YouTube privacy-enhanced (`youtube-nocookie.com/embed/...`) or Vimeo (`player.vimeo.com/video/...`) embed URL to a course in Django admin to show a course preview. Manage lesson titles, objectives, teaching notes, video links, and duration through the **Lessons** section in Django admin.

## Learner flow

Visitors can create an account from the navigation or enroll in a course directly. Choosing **Enroll** while signed out opens account creation with that course selected; after signup, the learner is enrolled and returned to the homepage, where that course now offers **Continue**. **Sign in** returns learners to their dashboard. Enrolled learners can open lessons, save private notes, and mark lesson progress. Course lessons and progress are only available to the enrolled account.

## Course programs, quizzes, and progress

The seven listed catalog programs each have a six-module syllabus with learning outcomes, applied practice, detailed lesson notes, and a final project brief. Every module lesson has a four-question quiz with answer explanations; learners need at least 70% to pass and can retry. Quiz attempts are kept per learner and are visible only to that learner. Course and dashboard progress combine completed lessons with passed quizzes. Product Design Essentials is no longer offered; it is unlisted while preserving existing learner records and access. Run the curriculum seeder after migrations when setting up a fresh database:

```bash
python manage.py migrate
python manage.py seed_curriculum
```

The seeder updates the provided curriculum without deleting existing lesson-progress records or private study notes. Instructors can manage courses, modules, lesson material, quiz questions, enrollments, and learner attempts in Django admin.
All seven listed catalog courses use supplied course images; these assets are bundled under `static/images/courses/` and their assignments are restored by the curriculum seeder.

## Production setup

Set a unique `DJANGO_SECRET_KEY`, set `DJANGO_DEBUG=0`, and configure `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, and `PUBLIC_SITE_URL` for the deployment. Production mode requires a secret key, redirects HTTP to HTTPS, enables secure session and CSRF cookies, and enables HSTS. Set `DJANGO_SECURE_PROXY_SSL_HEADER=1` only when a trusted HTTPS-terminating proxy reliably sets `X-Forwarded-Proto`; otherwise Django may not recognize HTTPS correctly. HSTS applies to the host by default; enable `DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS=1` only if every subdomain uses HTTPS, and enable `DJANGO_SECURE_HSTS_PRELOAD=1` only if you intend to meet browser preload requirements. Back up the SQLite database file regularly, configure verified SMTP delivery, and set up static-file hosting before accepting real learners. The `/health/` endpoint returns only application/database availability and responds with HTTP 503 when the database cannot be reached.

Password reset is available from the sign-in page. It uses Django's built-in token-based reset flow and the configured SMTP backend; with no SMTP server configured, messages are written to the development console and are not delivered to inboxes.

## Deploying the full application

GitHub Pages serves static files only; it cannot run this Django application, process sign-ins/enrollments, send email, or save learner progress. Keep the source in GitHub and deploy the app to a Python-capable host. This repository includes `render.yaml` for Render: create a Render Blueprint from the GitHub repository, then set the SMTP environment variables in the Render dashboard if you need real email delivery. The blueprint provisions a persistent PostgreSQL database on Render's smallest paid plan; review current pricing before deploying. Render's free Postgres databases expire after 30 days and are not suitable for learner records. The blueprint runs migrations, seeds course content, collects static assets, and starts Gunicorn.

Do not publish `db.sqlite3`, `.env`, or secret values to GitHub. A `github.io` URL cannot directly serve the full Django app; after deployment, use the HTTPS URL provided by the Python host (or connect a domain you own to that host).
