# RideRegistry

A Django-based vehicle registration and management system for maintaining vehicle records, owner information and registration details.

### Screenshots

![RideRegistry Homepage](output/screenshots/homepage.png)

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
- `django-crispy-forms` & `crispy-bootstrap5`

### Project Structure

```text
.
├── config/                 # Project settings, root URLs, and WSGI/ASGI entrypoints
├── registry/               # Core app: models, forms, views, URLs, admin, migrations, tests
├── static/css/             # RideRegistry stylesheet
├── templates/              # Base layout, auth pages, landing page, and dashboard templates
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
.\venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure environment variables:

Copy `.env.example` to `.env` (or export the variables in your shell) and set a secure secret key:

```powershell
$env:DJANGO_SECRET_KEY="replace-with-a-random-secret-key"
$env:DJANGO_DEBUG="True"
$env:DJANGO_ALLOWED_HOSTS="127.0.0.1,localhost"
```

5. Apply Django migrations:

```bash
python manage.py migrate
```

6. Create a superuser (optional, for administrator access):

```bash
python manage.py createsuperuser
```

7. Run the development server:

```bash
python manage.py runserver
```

### Usage

1. Open `http://127.0.0.1:8000/` to view the RideRegistry landing page.
2. Click **Create account** to register a new user, or **Sign in** with an existing account.
3. From the **Dashboard**, view registration statistics, search or filter vehicles, and click **Add Vehicle** to register a new vehicle.
4. Click any vehicle's registration number or action buttons to view details, inspect activity logs, edit specifications, or delete the record.
5. Administrators can open **Manage Users** from the sidebar to search, activate/deactivate, or remove user accounts.
