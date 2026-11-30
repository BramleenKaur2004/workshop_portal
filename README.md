# Departmental Workshop & Speaker Portal

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.x%20%2F%206.x-green.svg)](https://www.djangoproject.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A web platform tailored for a **Postgraduate Department of Computer Science** to streamline, validate, and coordinate departmental workshops, research colloquia, and guest speaker seminars.

Replacing error-prone spreadsheets, this portal prevents duplicate speaker schedules, enforces strict venue and seat capacities, validates real user profile photos, and provides scholars and coordinators with a responsive, accessible interface built with pure semantic HTML5 and modern CSS (no third-party JS/CSS frameworks).

---

## Table of Contents
- [1. Overview & Architecture](#1-overview--architecture)
- [2. Features](#2-features)
- [3. Tech Stack](#3-tech-stack)
- [4. UI & Interface Architecture](#4-ui--interface-architecture)
- [5. Local Development Setup](#5-local-development-setup)
- [6. Environment Variables](#6-environment-variables)
- [7. Running the Test Suite](#7-running-the-test-suite)
- [8. Deployment Guide](#8-deployment-guide)
  - [8.1 Deploying to Render (Recommended)](#81-deploying-to-render-recommended)
  - [8.2 Alternative: Deploying to PythonAnywhere](#82-alternative-deploying-to-pythonanywhere)
  - [8.3 Media Files in Production](#83-media-files-in-production)
- [9. Git Remote Setup & Push Instructions](#9-git-remote-setup--push-instructions)
- [10. Live URL Placeholder](#10-live-url-placeholder)
- [11. Known Limitations & Future Roadmap](#11-known-limitations--future-roadmap)

---

## 1. Overview & Architecture

Coordinators previously faced duplicate schedule bookings, missing speaker contact details, and unverified attendee capacities. This platform resolves these issues through:
- **`accounts` App**: Handles authentication (signup, login, logout), user profiles (`Profile` model tied 1-to-1 to Django `User`), avatar upload with Pillow verification, and auto-cleanup of old image files.
- **`workshops` App**: Core domain logic managing `Workshop` sessions, duplicate constraint prevention, date/time/duration rules, status review workflows (proposed, approved, rejected), seat limits, and pagination.

```
workshop_portal/
├── accounts/                  # Authentication, scholar profiles, signals, Pillow image validator
│   ├── models.py              # Profile model (OneToOne User, avatar, bio, department role)
│   ├── signals.py             # Auto-creates Profile, cleans up old avatars from disk
│   ├── validators.py          # Strict Pillow image check (size <= 2MB, formats: jpg, png, webp)
│   ├── forms.py               # SignUpForm, UserUpdateForm, ProfileUpdateForm
│   ├── views.py               # SignUpView, CustomLoginView, ProfileDetailView, ProfileUpdateView
│   └── tests.py               # Auth, image validation, signal lifecycle tests
├── workshops/                 # Workshop catalog and domain operations
│   ├── models.py              # Workshop entity, unique constraints, timing badges, clean()
│   ├── forms.py               # WorkshopForm with HTML5 validation attributes
│   ├── views.py               # WorkshopListView, DetailView, CreateView, UpdateView, DeleteView
│   ├── management/commands/   # seed_workshops.py (seeds 14 realistic sample workshops)
│   └── tests.py               # Validation, CRUD permissions, pagination, and search tests
├── templates/                 # Semantic HTML5 templates
│   ├── base.html              # Core layout with responsive navigation, skip link, messages
│   ├── partials/              # _workshop_card.html, _pagination.html, _form_errors.html
│   ├── accounts/              # login.html, signup.html, profile.html, profile_edit.html
│   ├── workshops/             # workshop_list.html, workshop_detail.html, workshop_form.html, workshop_confirm_delete.html
│   ├── 404.html               # Custom accessible 404 error template
│   └── 500.html               # Custom accessible 500 error template
├── static/
│   ├── css/style.css          # Mobile-first responsive CSS (pure vanilla CSS, custom properties)
│   ├── js/validation.js       # Lightweight inline validation hints (pure vanilla JS)
│   └── img/default-avatar.png # Departmental placeholder avatar
├── manage.py
├── requirements.txt           # Production dependencies
├── Procfile                   # Gunicorn WSGI web process
├── runtime.txt                # Python runtime specification (python-3.11.9)
├── build.sh                   # Render automated build & migration script
├── render.yaml                # Render Infrastructure-as-Code Blueprint
├── .env.example               # Template environment configuration
└── README.md
```

---

## 2. Features

### 2.1 Multi-Tier Validation & Business Rules
- **Anti-Duplicate Constraint**: The database enforces `unique_workshop_title_speaker_date` across `title` + `speaker_name` + `session_date`. The form and model `clean()` catch duplicates gracefully and present readable warnings.
- **Session Date**: Must be in the present or future (`session_date >= today`). Past dates are strictly rejected.
- **Time & Duration**: `end_time` must be chronologically after `start_time`. Session duration must be between **30 minutes** and **8 hours**.
- **Seat Capacity**: Positive integer between **1** and **500** seats (departmental auditorium ceiling).
- **Strict Image Validation**:
  - Max file size: 2 MB.
  - Allowed extensions: `.jpg`, `.jpeg`, `.png`, `.webp`.
  - Content integrity verification using Pillow (`image.verify()`) to reject corrupted files or scripts disguised as images.
  - Auto-deletion of orphaned avatar files when a new photo is uploaded.

### 2.2 Rich Visual Feedback & Badges
- **Computed Status Badges**:
  - Timing: `"Upcoming"`, `"Today"`, or `"Completed"`.
  - Review Status: `"Approved"`, `"Pending Review"`, or `"Rejected"`.
  - Capacity: `"Seats Left: N"` or `"Full"`.
- **Live Departmental Metrics**: Real-time counter cards on the portal home page tracking:
  - Total Workshops.
  - Upcoming Sessions.
  - Total Seat Capacity.

### 2.3 Search, Filtering & Resilient Pagination
- **Search**: Case-insensitive substring matching across `title`, `speaker_name`, and `venue`.
- **Filters**: Filter by review status (`Approved`, `Proposed`, `Rejected`) and schedule (`Upcoming`, `Today`, `Past`).
- **Paginator**: Fixed at 5 items per page with Prev, Next, numbered pages, and current page highlighting.
- **Parameter Preservation**: Search queries and active filters are maintained when navigating across pages (`&q=...&status=...`).
- **Resilient Fallback**: Out-of-range (`?page=9999`) or non-numeric (`?page=invalid`) parameters never raise 404 or 500 errors; they gracefully return the last or first page.

### 2.4 Security & Permissions
- **Authenticated CRUD**: Any logged-in scholar/coordinator can propose workshops.
- **Ownership Enforcement**: Only the owner (the user who created the proposal) or department staff/superusers can edit or delete a workshop.
- **Delete Confirmation**: Dedicated cancellation page requiring explicit confirmation.

---

## 3. Tech Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Backend Framework** | Django 5.x / 6.x | Python web framework |
| **Language** | Python 3.11+ | Modern type annotations, async-capable runtime |
| **Database** | SQLite (Dev) / PostgreSQL (Prod) | Switched seamlessly via `DATABASE_URL` (`dj-database-url`) |
| **Image Engine** | Pillow (PIL) | Binary inspection and avatar image processing |
| **Configuration** | `python-decouple` | Twelve-factor configuration via `.env` |
| **Static Files** | WhiteNoise 6.x | Compressed and cached static asset pipeline |
| **WSGI Server** | Gunicorn | High-concurrency production HTTP server |
| **Frontend** | Vanilla HTML5 & CSS3 | Pure semantic markup, Grid & Flexbox, no frameworks |
| **Client Scripts** | Vanilla JavaScript | Accessible client-side validation hints (zero libraries) |

---

## 4. UI & Interface Architecture

```
+-----------------------------------------------------------------------------------------+
| [CS] Workshop Portal   POSTGRADUATE COMPUTER SCIENCE       Workshops  + New Proposal  @user |
+-----------------------------------------------------------------------------------------+
|                                                                                         |
|  Departmental Workshop & Speaker Portal                                                 |
|  Explore research seminars, technical workshops, and visiting speaker colloquia.        |
|                                                                                         |
|  [ 14 Total Workshops ]        [ 12 Upcoming Sessions ]        [ 845 Seats Capacity ]   |
|                                                                                         |
|  Search: [ Deep Learning........ ]  Status: [ Approved v ]  Schedule: [ Upcoming v ]     |
|                                                                                         |
|  +-----------------------------------+  +-----------------------------------+           |
|  | [UPCOMING]  [APPROVED]  [SEATS: 60] | | [UPCOMING]  [APPROVED]  [SEATS: 45] |           |
|  | Scalable Transformer Attention    |  | Post-Quantum Lattice Cryptography |           |
|  | Speaker: Dr. Ashish Vaswani       |  | Speaker: Dr. Peter Shor           |           |
|  | Date: Thursday, Dec 03, 2026      |  | Date: Monday, Dec 07, 2026        |           |
|  | Time: 10:00 - 12:30 | Turing Hall |  | Time: 11:00 - 13:00 | Shannon Lab |           |
|  | [View Details] [Edit] [Delete]    |  | [View Details]                    |           |
|  +-----------------------------------+  +-----------------------------------+           |
|                                                                                         |
|                             Page 1 of 3 (14 total entries)                              |
|                          << First  < Prev  [1]  2  3  Next >  Last >>                   |
+-----------------------------------------------------------------------------------------+
| (c) 2026 Department of Computer Science. Postgraduate Workshop & Speaker Portal.        |
+-----------------------------------------------------------------------------------------+
```

---

## 5. Local Development Setup

### Prerequisites
- Python 3.11 or newer
- Git

### Step-by-Step Instructions

1. **Clone the repository**:
   ```bash
   git clone <my-repo-url>
   cd workshop_portal
   ```

2. **Create and activate a virtual environment**:
   ```bash
   # On macOS/Linux:
   python3 -m venv venv
   source venv/bin/activate

   # On Windows (PowerShell):
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   # On Linux/macOS:
   cp .env.example .env

   # On Windows:
   Copy-Item .env.example .env
   ```

5. **Run database migrations**:
   ```bash
   python manage.py migrate
   ```

6. **Seed realistic demonstration data** (14 workshops and demo `coordinator` user):
   ```bash
   python manage.py seed_workshops
   ```
   *Demo Coordinator Credentials created:*
   - **Username**: `coordinator`
   - **Password**: `PortalPass2026!`

7. **Create a superuser (optional for Django admin access)**:
   ```bash
   python manage.py createsuperuser
   ```

8. **Start the development server**:
   ```bash
   python manage.py runserver
   ```
   Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

---

## 6. Environment Variables

All settings are managed via `python-decouple`. Adjust these in `.env`:

| Variable | Required | Default | Description |
| :--- | :---: | :--- | :--- |
| `SECRET_KEY` | **Yes** | Insecure fallback | Unique cryptographic signing key |
| `DEBUG` | No | `True` | Set `False` in production |
| `ALLOWED_HOSTS` | **Yes** | `localhost,127.0.0.1,[::1]` | Comma-separated list of hostnames |
| `DATABASE_URL` | No | SQLite local path | PostgreSQL connection string |
| `CSRF_TRUSTED_ORIGINS` | No | `http://localhost:8000` | Comma-separated trusted HTTPS origins |
| `USE_CLOUDINARY` | No | `False` | Enable Cloudinary media storage |
| `CLOUDINARY_URL` | No | Blank | Cloudinary credentials URL |
| `SECURE_SSL_REDIRECT` | No | `False` | Enforce HTTPS redirect in production |

---

## 7. Running the Test Suite

The test suite contains **39 comprehensive unit tests** covering model validations, strict Pillow image security, permissions, CRUD workflows, and pagination.

Run the test suite with:
```bash
python manage.py test
```

To run tests with detailed verbosity:
```bash
python manage.py test -v 2
```

To run individual test classes:
```bash
# Model validation tests
python manage.py test workshops.tests.WorkshopModelValidationTests

# CRUD permissions tests
python manage.py test workshops.tests.WorkshopCRUDViewTests

# Pagination & search tests
python manage.py test workshops.tests.WorkshopPaginationAndSearchTests

# Auth & profile image tests
python manage.py test accounts.tests.AuthAndProfileTests
```

---

## 8. Deployment Guide

### 8.1 Deploying to Render (Recommended)

Render provides native support for Django with automated PostgreSQL databases.

#### Option A: Using the Infrastructure Blueprint (`render.yaml`)
1. Push your repository to GitHub.
2. In the [Render Dashboard](https://dashboard.render.com/), click **New +** -> **Blueprint**.
3. Select your repository. Render automatically reads `render.yaml` and sets up:
   - Python Web Service with `gunicorn workshop_portal.wsgi:application`
   - Managed PostgreSQL database
   - Automatic execution of `./build.sh` (collectstatic, migrations, and seeding)
4. Click **Apply**.

#### Option B: Manual Web Service Setup
1. In Render, create a **PostgreSQL Database** (free tier). Copy the **Internal Database URL**.
2. Create a **New Web Service**:
   - **Environment**: Python
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn workshop_portal.wsgi:application`
3. Under **Environment Variables**, set:
   - `PYTHON_VERSION`: `3.11.9`
   - `SECRET_KEY`: (Generate a secure key)
   - `DEBUG`: `False`
   - `ALLOWED_HOSTS`: `.onrender.com,localhost`
   - `CSRF_TRUSTED_ORIGINS`: `https://your-service-name.onrender.com`
   - `DATABASE_URL`: (Paste Internal Database URL)
4. Click **Create Web Service**.

---

### 8.2 Alternative: Deploying to PythonAnywhere

1. In PythonAnywhere, open a **Bash Console** and clone your repository:
   ```bash
   git clone <my-repo-url>
   cd workshop_portal
   ```
2. Create a virtualenv with Python 3.11:
   ```bash
   mkvirtualenv --python=/usr/bin/python3.11 workshop-env
   pip install -r requirements.txt
   ```
3. Set up the Web App tab:
   - Choose **Manual Configuration** -> **Python 3.11**.
   - Set virtualenv path to `/home/<your-username>/.virtualenvs/workshop-env`.
4. Edit the WSGI configuration file (`/var/www/<your-username>_pythonanywhere_com_wsgi.py`):
   ```python
   import os
   import sys

   path = '/home/<your-username>/workshop_portal'
   if path not in sys.path:
       sys.path.append(path)

   os.environ['DJANGO_SETTINGS_MODULE'] = 'workshop_portal.settings'
   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```
5. Configure static files mapping:
   - **URL**: `/static/` &rarr; **Directory**: `/home/<your-username>/workshop_portal/staticfiles`
   - **URL**: `/media/` &rarr; **Directory**: `/home/<your-username>/workshop_portal/media`
6. Run migrations & collectstatic:
   ```bash
   python manage.py migrate
   python manage.py collectstatic --no-input
   python manage.py seed_workshops
   ```
7. Click **Reload <your-username>.pythonanywhere.com**.

---

### 8.3 Media Files in Production

> [!WARNING]
> Render's container disk is **ephemeral**. Any profile images uploaded to local storage (`media/profiles/`) will be deleted whenever the container restarts or redeploys.

For production image persistence:
1. **Cloudinary (Built-in Support)**:
   Set the following environment variables on Render:
   - `USE_CLOUDINARY=True`
   - `CLOUDINARY_URL=cloudinary://<api_key>:<api_secret>@<cloud_name>`
   The platform will automatically route uploaded avatars to Cloudinary CDN storage.
2. **Persistent Disk (Render Paid Plan)**:
   Attach a persistent disk mounted at `/var/data` and configure `MEDIA_ROOT = '/var/data/media'`.

---

## 9. Git Remote Setup & Push Instructions

To push this repository to your personal or departmental GitHub account:

```bash
# 1. Add your GitHub remote repository
git remote add origin <my-repo-url>

# 2. Ensure main branch is selected
git branch -M main

# 3. Push all commits and branches
git push -u origin main
```

---

## 10. Live URL Placeholder

- **Production URL**: `https://cs-workshop-portal.onrender.com` *(Placeholder for deployment)*
- **Local Development URL**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## 11. Known Limitations & Future Roadmap

1. **Email Confirmations**: Speaker confirmation emails are currently logged via console backend. Production integration with SendGrid or Amazon SES can be enabled by adding SMTP settings.
2. **Calendar Export (.ics)**: An iCalendar export endpoint can be added to let scholars directly add sessions to Google Calendar or Apple Calendar.
3. **Attendee RSVPs**: The current version models seating capacity and availability; a direct RSVP reservation model for individual attendee accounts can be built as a follow-up feature.
