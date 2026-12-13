# Django Setup Wizard 🧙‍♂️

An automated Django project setup script that creates a complete Django REST Framework development environment in minutes.

[![PyPI](https://img.shields.io/pypi/v/django-setup-wizard.svg)](https://pypi.org/project/django-setup-wizard/)
[![CI](https://github.com/vadim-cebanu/django-setup-wizard/actions/workflows/ci.yml/badge.svg)](https://github.com/vadim-cebanu/django-setup-wizard/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Django](https://img.shields.io/badge/django-5.2%20%7C%206-green.svg)](https://www.djangoproject.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/vadim-cebanu/django-setup-wizard/blob/main/LICENSE)

## ✨ Features

- 🚀 **Fully Automated** - One command to set up everything
- 🐍 **Virtual Environment** - Creates and configures a Python virtual environment (`venv/`) automatically
- 🔧 **Django + DRF** - Installs Django, Django REST Framework, django-cors-headers, and python-dotenv
- ⚙️ **Pre-configured** - DRF, CORS, and `.env`-based settings already wired up in `settings.py`
- 🔑 **Secure by Default** - Generates a random `SECRET_KEY` and stores it in `.env` (with a `.env.example` template)
- 📱 **Sample API App** - Creates an `api` app with a working `HelloViewSet`, serializer, and routed URLs
- ➕ **Additional Apps** - Optionally create more Django apps, auto-registered in `INSTALLED_APPS`
- 🗄️ **Database Ready** - Runs all migrations automatically
- 📄 **Helper Files** - Generates `requirements.txt`, `.gitignore`, and a project-specific `README.md`
- 🐳 **Optional Docker Support** - Generates a Dockerfile, docker-compose.yml, and .dockerignore on request
- 🧑‍💻 **VS Code Integration** - Offers to open the finished project in a new VS Code window

## 📋 Requirements

- Python 3.10 or higher
- pip (Python package installer)
- Internet connection (for downloading packages)

> [!NOTE]
> Django 6 needs Python 3.12+. On Python 3.10 and 3.11 the wizard installs Django 5.2 LTS instead.

## 🚀 Quick Start

### 1. Run the Wizard

With [pipx](https://pipx.pypa.io/), no installation needed:

```bash
pipx run django-setup-wizard
```

Or install it with pip:

```bash
pip install django-setup-wizard
django-setup-wizard
```

Or run it from source:

```bash
git clone https://github.com/vadim-cebanu/django-setup-wizard.git
cd django-setup-wizard
python3 django_setup_wizard.py
```

### 2. Follow the Interactive Prompts

The wizard will ask you:
- **Installation directory**: Where to create the project (e.g., `~/projects/my_api`) — this becomes the project root itself, not a parent folder
- **Project name**: Name for your Django project (e.g., `my_api`)
- **Additional apps**: Whether you want to create more Django apps beyond the sample `api` app
- **Docker support**: Whether to generate Docker files for the project
- **VS Code**: Whether to open the finished project in VS Code (only asked if VS Code is detected)

> [!TIP]
> Choose a new or empty folder. The wizard creates the project directly in it, not in a subfolder.

### 3. Wait for Completion ⏱️

The script will automatically:
1. Create a virtual environment (`venv/`)
2. Install Django, Django REST Framework, django-cors-headers, and python-dotenv
3. Create the Django project structure
4. Configure DRF, CORS, and environment-variable-based settings
5. Generate a `.env` / `.env.example` with a secure random `SECRET_KEY`
6. Create a sample `api` app with a working endpoint
7. Optionally create additional apps
8. Configure URL routing
9. Run database migrations
10. Generate `requirements.txt`, `.gitignore`, and a project `README.md`
11. Optionally set up Docker (Dockerfile, docker-compose.yml, .dockerignore)

## 📦 What Gets Created

```
/your/chosen/location/            # This IS the project root (no extra nesting)
├── venv/                         # Virtual environment
├── manage.py
├── db.sqlite3
├── requirements.txt
├── .gitignore
├── .env                          # SECRET_KEY, DEBUG, ALLOWED_HOSTS
├── .env.example                  # Template without sensitive values
├── README.md                     # Generated docs for the new project
├── {project_name}/
│   ├── settings.py                # DRF, CORS, and .env pre-configured
│   ├── urls.py                    # Wired to include api.urls
│   ├── wsgi.py
│   └── asgi.py
├── api/                          # Sample app
│   ├── views.py                   # HelloViewSet
│   ├── serializers.py             # HelloSerializer
│   └── urls.py
├── Dockerfile                    # (optional) Docker image definition
├── docker-compose.yml            # (optional) Docker Compose service definition
└── .dockerignore                 # (optional) Files excluded from the Docker build context
```

## 💻 Usage After Installation

### Activate Virtual Environment

```bash
# Linux/macOS
source /path/to/your/project/venv/bin/activate

# Windows
\path\to\your\project\venv\Scripts\activate
```

### Start Development Server

```bash
cd /path/to/your/project
python manage.py runserver
```

### Access Your Application 🌐

- **Admin panel**: http://127.0.0.1:8000/admin/
- **API root**: http://127.0.0.1:8000/api/
- **Hello API**: http://127.0.0.1:8000/api/hello/
- **Status check**: http://127.0.0.1:8000/api/hello/status/

### Create Admin User 👤

```bash
python manage.py createsuperuser
```

### Create New App 📱

```bash
python manage.py startapp app_name
```

### Stop Server 🛑

Press `Ctrl+C` in the terminal

## 🔍 Features in Detail

### Input Validation
- Validates project and app names (must be a valid Python identifier)
- Rejects Python reserved words (such as `class` or `import`)
- Rejects names that could cause conflicts (`api`, `test`, `django`, `models`, `views`, `urls`, `rest_framework`, `corsheaders`)
- Rejects app names already used by Django (`admin`, `auth`, `contenttypes`, `sessions`, `messages`, `staticfiles`)
- Warns and asks for confirmation if the target directory already contains files, and keeps any file it replaces as a `.bak` copy

### Django REST Framework Pre-configuration

The script automatically adds to your Django settings:
- `rest_framework` and `corsheaders` in `INSTALLED_APPS`
- CORS middleware: all origins allowed only while `DEBUG` is on, otherwise only the origins listed in `CORS_ALLOWED_ORIGINS`
- A `REST_FRAMEWORK` config block (session auth, pagination; `AllowAny` in development, `IsAuthenticated` when `DEBUG` is off)
- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` read from `.env` via `python-dotenv`
- No insecure fallback: the project refuses to start if `SECRET_KEY` is missing

### Sample API App

A `HelloViewSet` is generated in `api/views.py` with two endpoints:
- `GET /api/hello/` - returns a welcome message
- `GET /api/hello/status/` - returns an operational status check

### Information Preservation

A `README.md` is generated inside the new project with:
- Activation instructions
- Common Django commands
- API endpoint URLs
- An overview of the generated file structure
- Docker instructions (if Docker support was enabled)

## 🐳 Docker Support

During setup, the wizard will ask if you want to set up Docker for the project. If you accept, it will:

- Check whether Docker and Docker Compose are installed, and print OS-specific install instructions if they're missing
- Generate a `Dockerfile` (based on `python:3.12-slim`, running as a non-root user)
- Generate a `docker-compose.yml` with a single `web` service running the dev server
- Generate a `.dockerignore` to keep the build context clean

Once created, you can run the project with:

```bash
docker compose up --build
```

The app will be available at http://127.0.0.1:8000/

> [!WARNING]
> The generated project is set up for development: `DEBUG=True` in `.env`, and Docker runs Django's development server. Before deploying, set `DEBUG=False`, configure `ALLOWED_HOSTS`, and use a production server such as Gunicorn.

## ❓ Troubleshooting

### Permission Issues

If you get permission errors, ensure the script is executable:

```bash
chmod +x django_setup_wizard.py
```

### Python Not Found

Make sure Python 3 is installed:

```bash
python3 --version
```

### pip Not Found

Install pip if missing:

```bash
# Ubuntu/Debian
sudo apt install python3-pip

# Fedora
sudo dnf install python3-pip

# macOS
python3 -m ensurepip
```

### Virtual Environment Module Missing

Install the venv module:

```bash
# Ubuntu/Debian
sudo apt install python3-venv

# Fedora
sudo dnf install python3-venv
```

## 🧪 Testing

An end-to-end smoke test runs the wizard non-interactively, then checks the generated project (settings, files, and the `/api/hello/` endpoints):

```bash
bash tests/smoke_test.sh
```

GitHub Actions runs it on every push and pull request, and once a week, on Python 3.10, 3.12 and 3.13, so a new Django release that breaks the wizard is caught early.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests

## 📄 License

This project is open source and available under the MIT License.

## 👤 Author

**Vadim Cebanu**
- GitHub: [@vadim-cebanu](https://github.com/vadim-cebanu)

## ⭐ Show Your Support

Give a ⭐️ if this project helped you!

---

**Happy Coding!** 🎉
