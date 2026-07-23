# Django Setup Wizard 🧙‍♂️

An automated Django project setup script that creates a complete Django REST Framework development environment in minutes.

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Django](https://img.shields.io/badge/django-4.0+-green.svg)](https://www.djangoproject.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## ✨ Features

- 🚀 **Fully Automated** - One command to set up everything
- 🐍 **Virtual Environment** - Creates and configures Python virtual environment automatically
- 🔧 **Django + DRF** - Installs Django and Django REST Framework
- ⚙️ **Pre-configured** - DRF already configured in settings.py
- 🗄️ **Database Ready** - Runs all migrations automatically
- ✅ **Verified Setup** - Tests that the server starts correctly
- 🐳 **Optional Docker Support** - Generates a Dockerfile, docker-compose.yml, and .dockerignore on request
- 📝 **Documentation** - Saves all important commands and information

## 📋 Requirements

- Python 3.8 or higher
- pip (Python package installer)
- Internet connection (for downloading packages)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/vadim-cebanu/Django_setup_app.git
cd Django_setup_app
```

### 2. Make it Executable (Optional)

```bash
chmod +x django_setup_wizard.py
```

### 3. Run the Script

```bash
python3 django_setup_wizard.py
```

Or if you made it executable:

```bash
./django_setup_wizard.py
```

### 4. Follow the Interactive Prompts

The wizard will ask you:
- **Installation directory**: Where to create the project (e.g., `~/projects`)
- **Project name**: Name for your Django project (e.g., `my_api`)
- **Confirmation**: Confirm to proceed with installation

### 5. Wait for Completion ⏱️

The script will automatically:
1. Create a virtual environment
2. Install Django and Django REST Framework
3. Create the Django project structure
4. Configure DRF in settings
5. Run database migrations
6. Optionally set up Docker (Dockerfile, docker-compose.yml, .dockerignore)

The whole process takes 2-3 minutes. ☕

## 📦 What Gets Created

```
/your/chosen/location/
├── {project_name}_env/          # Virtual environment
├── {project_name}/              # Django project
│   ├── manage.py
│   ├── db.sqlite3
│   └── {project_name}/
│       ├── settings.py          # DRF pre-configured
│       ├── urls.py
│       ├── wsgi.py
│       └── asgi.py
├── Dockerfile                    # (optional) Docker image definition
├── docker-compose.yml            # (optional) Docker Compose service definition
├── .dockerignore                 # (optional) Files excluded from the Docker build context
└── {project_name}_info.txt      # Saved commands and info
```

## 💻 Usage After Installation

### Activate Virtual Environment

```bash
# Linux/macOS
source /path/to/your/{project_name}_env/bin/activate

# Windows
\path\to\your\{project_name}_env\Scripts\activate
```

### Start Development Server

```bash
cd /path/to/your/{project_name}
python manage.py runserver
```

### Access Your Application 🌐

- **Main site**: http://127.0.0.1:8000/
- **Admin panel**: http://127.0.0.1:8000/admin/
- **API**: http://127.0.0.1:8000/api/ (after you configure routes)

### Create Admin User 👤

```bash
python manage.py createsuperuser
```

### Create New App 📱

```bash
python manage.py startapp api
```

### Stop Server 🛑

Press `Ctrl+C` in the terminal

## 🧪 Test Mode

Run the script in test mode to see what it does without actually installing:

```bash
python3 django_setup_wizard.py --test
```

## 🔍 Features in Detail

### Input Validation
- Validates project names (must start with letter, alphanumeric + underscores only)
- Checks for existing projects to prevent accidental overwrites
- Validates directory paths

### Safety Features
- Won't overwrite existing projects
- Checks for required tools (Python, pip, venv)
- Verifies successful installation at each step
- Provides clear error messages

### Django REST Framework Pre-configuration

The script automatically adds DRF to your Django settings:
- Adds `'rest_framework'` to `INSTALLED_APPS`
- Ready to create API endpoints immediately

### Information Preservation

All important information is saved to `{project_name}_info.txt`:
- Virtual environment path
- Project location
- Activation commands
- Common Django commands
- Server URLs

## 🐳 Docker Support

During setup, the wizard will ask if you want to set up Docker for the project. If you accept, it will:

- Check whether Docker and Docker Compose are installed, and print OS-specific install instructions if they're missing
- Generate a `Dockerfile` (based on `python:3.12-slim`)
- Generate a `docker-compose.yml` with a single `web` service running the dev server
- Generate a `.dockerignore` to keep the build context clean

Once created, you can run the project with:

```bash
docker compose up --build
```

The app will be available at http://127.0.0.1:8000/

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

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Author

Created to simplify Django project setup and make it accessible for everyone.

## Support

If you encounter any issues or have questions, please open an issue on GitHub.

---

**Happy Coding! 🚀**
