# RideRegistry

A Django-based vehicle registration and management system for maintaining vehicle records, owner information and registration details.

### Screenshots

![RideRegistry Dashboard](output/screenshots/dashboard.png)

![RideRegistry Login](output/screenshots/login.png)

### Features

- User authentication (sign in, registration, and logout)
- Role-based access: standard users manage their own vehicles; administrators oversee all vehicles and user accounts
- Vehicle CRUD (add, view details, edit, and delete with confirmation)
- Vehicle specifications and owner contact records (Car, Bike, and Truck support)
- Search by registration number, brand, model, or owner name
- Filtering by brand and vehicle type, sorting, and pagination
- Automatic activity logs for vehicle creation and updates
- Admin user management (search, role/status filtering, activate/deactivate, and delete)

### Tech Stack

- Python 3, Django 5.2
- SQLite (default local database)
- HTML5, CSS3, Bootstrap 5, Lucide Icons
- `django-crispy-forms`, `crispy-bootstrap5`, and `python-dotenv`

### Project Structure

```text
.
├── config/                 # Project settings, root URLs, and WSGI/ASGI entrypoints
├── registry/               # Core app: models, forms, views, URLs, admin, migrations, tests
├── static/css/             # RideRegistry stylesheet
├── templates/              # Application templates
├── output/screenshots/     # Application screenshots
├── .env.example            # Environment variable template
├── manage.py
└── requirements.txt
```

### Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/UTKARSHK1506/Vehicle-Registration-Database-System.git
cd Vehicle-Registration-Database-System
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
# Windows (PowerShell)
.\\venv\\Scripts\\Activate.ps1
# macOS / Linux
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create your local environment file from the example:

```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and replace `DJANGO_SECRET_KEY` with a newly generated secret. Generate one with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Keep `.env` private; it is excluded from Git. The application loads this file automatically.

5. Apply Django migrations:

```bash
python manage.py migrate
```

6. Create an administrator account (optional):

```bash
python manage.py createsuperuser
```

7. Start the development server:

```bash
python manage.py runserver
```

### Usage

1. Open `http://127.0.0.1:8000/` to view the RideRegistry landing page.
2. Select **Create account** to register or **Sign in** to access an existing account.
3. Use the dashboard to view registration statistics, search and filter vehicles, and add vehicle records.
4. Open a vehicle record to view its details, activity history, edit its information, or delete it.
5. Administrators can use **Manage Users** to search, activate, deactivate, or remove user accounts.
