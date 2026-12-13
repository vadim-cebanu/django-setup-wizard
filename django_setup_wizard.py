#!/usr/bin/env python3
"""
Automated setup script for Django + DRF projects
"""
import keyword
import os
import re
import shutil
import sys
import subprocess
import platform
from pathlib import Path


def print_success(message):
    """Print success message"""
    print(f"✓ {message}")


def print_info(message):
    """Print info message"""
    print(f"ℹ {message}")


def print_warning(message):
    """Print warning message"""
    print(f"⚠ {message}")


def print_error(message):
    """Print error message"""
    print(f"✗ {message}")


def print_header(message):
    """Print header"""
    print(f"\n{'='*60}")
    print(f"{message.center(60)}")
    print(f"{'='*60}\n")


def run_command(command, cwd=None, check=True):
    """Run a command (list of arguments, no shell) and return the result"""
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            check=check,
            capture_output=True,
            text=True
        )
        return result
    except subprocess.CalledProcessError as e:
        print_error(f"Error executing command: {' '.join(command)}")
        print_error(f"Output: {e.stderr}")
        return None
    except FileNotFoundError as e:
        print_error(f"Command not found: {e}")
        return None


# Names that clash with Django internals or with the generated sample 'api' app
RESERVED_NAMES = ['api', 'test', 'django', 'models', 'views', 'urls', 'rest_framework', 'corsheaders']

# Apps that Django installs by default: a second app with the same label breaks the project
DJANGO_APP_NAMES = ['admin', 'auth', 'contenttypes', 'sessions', 'messages', 'staticfiles']


def write_file(path, content):
    """Write a generated file; an existing file with other content is kept as a .bak copy"""
    path = Path(path)
    if path.exists():
        if path.read_bytes() == content.encode('utf-8'):
            return
        backup = path.with_name(f'{path.name}.bak')
        number = 1
        while backup.exists():
            backup = path.with_name(f'{path.name}.bak{number}')
            number += 1
        shutil.copy2(path, backup)
        print_warning(f"{path.name} already existed. Your version was saved as {backup.name}")
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def get_valid_path():
    """Get a valid path from user"""
    while True:
        path = input("Where do you want to install the project? (e.g., /home/user/projects or C:\\projects): ").strip()
        
        if not path:
            print_warning("Please enter a valid path!")
            continue
        
        # Expand ~ for home directory and convert to absolute path
        path = os.path.abspath(os.path.expanduser(path))
        
        # Check if exists
        if not os.path.exists(path):
            create = input("Path doesn't exist. Do you want to create it? (yes/no): ").strip().lower()
            if create in ['yes', 'y']:
                try:
                    os.makedirs(path, exist_ok=True)
                    print_success(f"Path created: {path}")
                    return path
                except Exception as e:
                    print_error(f"Could not create path: {e}")
                    continue
            else:
                continue
        
        # Check if it's a directory
        if not os.path.isdir(path):
            print_warning("The specified path is not a directory!")
            continue
        
        return path


def get_project_name():
    """Get a valid project name"""
    while True:
        name = input("What should the project be named? (e.g., myproject): ").strip()
        
        if not name:
            print_warning("Please enter a project name!")
            continue
        
        # Check if name is valid for Python
        if not name.isidentifier():
            print_warning("Name must be valid for Python (no spaces, special characters, can't start with number)")
            continue
        
        if keyword.iskeyword(name):
            print_warning(f"'{name}' is a reserved word in Python. Choose another name.")
            continue
        
        if name in RESERVED_NAMES:
            print_warning(f"'{name}' may cause conflicts. Choose another name.")
            continue
        
        return name


def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print_error("You need Python 3.10 or newer!")
        print_info(f"Your version: {version.major}.{version.minor}")
        return False
    print_success(f"Python version {version.major}.{version.minor}.{version.micro} ✓")
    return True


def create_virtual_environment(project_path):
    """Create a virtual environment"""
    print_info("Creating virtual environment...")
    venv_path = os.path.join(project_path, 'venv')
    
    result = run_command([sys.executable, '-m', 'venv', 'venv'], cwd=project_path)
    
    if result:
        print_success("Virtual environment created!")
        return venv_path
    else:
        print_error("Could not create virtual environment!")
        return None


def get_python_command(venv_path):
    """Return the correct python command for venv"""
    if platform.system() == 'Windows':
        return os.path.join(venv_path, 'Scripts', 'python.exe')
    else:
        return os.path.join(venv_path, 'bin', 'python')


def install_packages(venv_path, project_path):
    """Install Django and DRF"""
    print_info("Installing Django and Django REST Framework...")
    
    python_cmd = get_python_command(venv_path)
    pip_cmd = [python_cmd, '-m', 'pip']
    
    # Upgrade pip (via "python -m pip" so it also works on Windows)
    print_info("Upgrading pip...")
    run_command(pip_cmd + ['install', '--upgrade', 'pip'], cwd=project_path)
    
    # Install packages (major versions pinned so a new release can't silently break the wizard)
    packages = [
        'django>=5.2,<7',
        'djangorestframework>=3.15,<4',
        'django-cors-headers>=4.4,<5',  # useful for APIs
        'python-dotenv>=1.0,<2',  # for environment variables
    ]
    
    for package in packages:
        print_info(f"Installing {package}...")
        result = run_command(pip_cmd + ['install', package], cwd=project_path)
        if result:
            print_success(f"{package} installed!")
        else:
            print_error(f"Error installing {package}!")
            return False
    
    return True


def create_django_project(venv_path, project_path, project_name):
    """Create Django project"""
    print_info(f"Creating Django project '{project_name}'...")
    
    python_cmd = get_python_command(venv_path)
    django_admin = os.path.join(os.path.dirname(python_cmd), 'django-admin')
    
    if platform.system() == 'Windows':
        django_admin += '.exe'
    
    # Create project
    result = run_command([django_admin, 'startproject', project_name, '.'], cwd=project_path)
    
    if result:
        print_success(f"Django project '{project_name}' created!")
        return True
    else:
        print_error("Error creating Django project!")
        return False


def create_env_file(project_path, project_name):
    """Create a sample .env file"""
    print_info("Creating .env file...")
    
    from secrets import token_urlsafe
    secret_key = token_urlsafe(50)
    
    env_content = f"""# Django Settings
SECRET_KEY={secret_key}
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=

"""
    
    env_path = os.path.join(project_path, '.env')
    write_file(env_path, env_content)
    
    print_success(".env file created!")
    
    # Create .env.example without sensitive data
    env_example_content = """# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=
"""
    
    env_example_path = os.path.join(project_path, '.env.example')
    write_file(env_example_path, env_example_content)
    
    print_success(".env.example file created!")


def configure_settings(project_path, project_name):
    """Configure settings.py for DRF"""
    print_info("Configuring settings.py for DRF...")
    
    settings_path = os.path.join(project_path, project_name, 'settings.py')
    
    try:
        with open(settings_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Add dotenv import at the top
        if 'from pathlib import Path' in content:
            content = content.replace(
                'from pathlib import Path',
                'from pathlib import Path\nimport os\nfrom django.core.exceptions import ImproperlyConfigured\nfrom dotenv import load_dotenv\n\n# Load environment variables from .env file\nload_dotenv(Path(__file__).resolve().parent.parent / ".env")'
            )
        
        # Replace SECRET_KEY with env variable
        # No insecure fallback: refuse to start without a key
        content, n = re.subn(
            r"SECRET_KEY = ['\"].*?['\"]",
            lambda _: (
                "SECRET_KEY = os.getenv('SECRET_KEY')\n"
                "if not SECRET_KEY:\n"
                "    raise ImproperlyConfigured('SECRET_KEY is not set. Add it to your .env file.')"
            ),
            content
        )
        if n != 1:
            raise RuntimeError("could not find SECRET_KEY in settings.py")
        
        # DEBUG and ALLOWED_HOSTS from env variables
        content, n = re.subn(
            r"^DEBUG = True$",
            "DEBUG = os.getenv('DEBUG', 'False').strip().lower() in ('1', 'true', 'yes')",
            content, flags=re.MULTILINE
        )
        if n != 1:
            raise RuntimeError("could not find DEBUG in settings.py")
        content, n = re.subn(
            r"^ALLOWED_HOSTS = \[\]$",
            "ALLOWED_HOSTS = [h.strip() for h in os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',') if h.strip()]",
            content, flags=re.MULTILINE
        )
        if n != 1:
            raise RuntimeError("could not find ALLOWED_HOSTS in settings.py")
        
        # Add DRF and CORS to INSTALLED_APPS
        if 'INSTALLED_APPS' in content:
            # Find the end of INSTALLED_APPS list
            apps_start = content.find('INSTALLED_APPS = [')
            if apps_start != -1:
                # Find the closing bracket
                bracket_count = 0
                i = apps_start + len('INSTALLED_APPS = [')
                while i < len(content):
                    if content[i] == '[':
                        bracket_count += 1
                    elif content[i] == ']':
                        if bracket_count == 0:
                            # Add apps before ]
                            new_apps = """    # DRF and extensions
    'rest_framework',
    'corsheaders',
"""
                            content = content[:i] + new_apps + content[i:]
                            break
                        bracket_count -= 1
                    i += 1
        
        # Add CORS middleware
        if 'MIDDLEWARE' in content:
            middleware_start = content.find('MIDDLEWARE = [')
            if middleware_start != -1:
                # Find first line after opening bracket
                first_line = content.find('\n', middleware_start) + 1
                indent = '    '
                cors_middleware = f"{indent}'corsheaders.middleware.CorsMiddleware',\n"
                content = content[:first_line] + cors_middleware + content[first_line:]
        
        # Add DRF configuration at the end
        drf_config = """

# Django REST Framework Settings
REST_FRAMEWORK = {
    # Open during development, login required otherwise
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny' if DEBUG
        else 'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 10,
}

# CORS Settings: all origins only in development, otherwise an explicit list from .env
CORS_ALLOW_ALL_ORIGINS = DEBUG
CORS_ALLOWED_ORIGINS = [o.strip() for o in os.getenv('CORS_ALLOWED_ORIGINS', '').split(',') if o.strip()]
"""
        content += drf_config
        
        with open(settings_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print_success("Settings.py configured for DRF!")
        return True
    except Exception as e:
        print_error(f"Error configuring settings: {e}")
        return False


def create_sample_app(venv_path, project_path, project_name):
    """Create a sample app with API"""
    print_info("Creating sample app 'api'...")
    
    python_cmd = get_python_command(venv_path)
    manage_py = os.path.join(project_path, 'manage.py')
    
    # Create app
    result = run_command([python_cmd, manage_py, 'startapp', 'api'], cwd=project_path)
    
    if not result:
        print_warning("Could not create sample app, but main project is ok.")
        return False
    
    # Add 'api' to INSTALLED_APPS
    settings_path = os.path.join(project_path, project_name, 'settings.py')
    try:
        with open(settings_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        content = content.replace(
            "'corsheaders',",
            "'corsheaders',\n    'api',"
        )
        
        with open(settings_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print_success("App 'api' created and added to settings!")
    except Exception as e:
        print_warning(f"Could not add 'api' to settings: {e}")
    
    # Create sample ViewSet and serializer
    create_sample_viewset(project_path)
    
    return True


def create_sample_viewset(project_path):
    """Create a sample ViewSet"""
    api_path = os.path.join(project_path, 'api')
    
    # Create serializers.py
    serializers_content = """from rest_framework import serializers


class HelloSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=200)
    timestamp = serializers.DateTimeField(read_only=True)
"""
    
    with open(os.path.join(api_path, 'serializers.py'), 'w', encoding='utf-8') as f:
        f.write(serializers_content)
    
    # Update views.py
    views_content = """from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from django.utils import timezone
from .serializers import HelloSerializer


class HelloViewSet(viewsets.ViewSet):
    \"\"\"
    Sample ViewSet to test the API
    \"\"\"
    
    def list(self, request):
        data = {
            'message': 'Welcome to your Django REST Framework API!',
            'timestamp': timezone.now()
        }
        serializer = HelloSerializer(data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def status(self, request):
        return Response({
            'status': 'operational',
            'message': 'API is working perfectly!',
            'timestamp': timezone.now()
        })
"""
    
    with open(os.path.join(api_path, 'views.py'), 'w', encoding='utf-8') as f:
        f.write(views_content)
    
    print_success("Sample ViewSet created in api/views.py!")


def add_app_to_settings(project_path, project_name, app_name):
    """Add an app to INSTALLED_APPS in settings.py"""
    settings_path = os.path.join(project_path, project_name, 'settings.py')
    
    try:
        with open(settings_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if app already in INSTALLED_APPS
        if f"'{app_name}'" in content or f'"{app_name}"' in content:
            print_info(f"App '{app_name}' already in INSTALLED_APPS")
            return True
        
        # Add app after 'api' or 'corsheaders'
        if "'api'," in content:
            content = content.replace(
                "'api',",
                f"'api',\n    '{app_name}',"
            )
        elif "'corsheaders'," in content:
            content = content.replace(
                "'corsheaders',",
                f"'corsheaders',\n    '{app_name}',"
            )
        else:
            print_warning(f"Could not automatically add '{app_name}' to INSTALLED_APPS")
            return False
        
        with open(settings_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return True
    except Exception as e:
        print_error(f"Error adding '{app_name}' to settings: {e}")
        return False


def create_additional_apps(venv_path, project_path, project_name):
    """Ask user to create additional apps"""
    print_header("Additional Apps")
    
    create_more = input("Do you want to create additional apps in this project? (yes/no): ").strip().lower()
    
    if create_more not in ['yes', 'y']:
        return
    
    python_cmd = get_python_command(venv_path)
    manage_py = os.path.join(project_path, 'manage.py')
    
    created_apps = []
    
    while True:
        app_name = input("\nEnter app name (or press Enter to finish): ").strip()
        
        if not app_name:
            break
        
        # Validate app name
        if not app_name.isidentifier():
            print_warning("App name must be valid for Python (no spaces, special characters, can't start with number)")
            continue
        
        if keyword.iskeyword(app_name):
            print_warning(f"'{app_name}' is a reserved word in Python. Choose another name.")
            continue
        
        if app_name in DJANGO_APP_NAMES:
            print_warning(f"'{app_name}' is already used by an app included in Django. Choose another name.")
            continue
        
        if app_name in RESERVED_NAMES or app_name == project_name:
            print_warning(f"'{app_name}' may cause conflicts. Choose another name.")
            continue
        
        # Check if app already exists
        app_path = os.path.join(project_path, app_name)
        if os.path.exists(app_path):
            print_warning(f"App '{app_name}' already exists!")
            continue
        
        # Create the app
        print_info(f"Creating app '{app_name}'...")
        result = run_command([python_cmd, manage_py, 'startapp', app_name], cwd=project_path)
        
        if result:
            # Add to INSTALLED_APPS
            if add_app_to_settings(project_path, project_name, app_name):
                print_success(f"App '{app_name}' created and added to settings!")
                created_apps.append(app_name)
            else:
                print_warning(f"App '{app_name}' created but not added to settings automatically.")
        else:
            print_error(f"Failed to create app '{app_name}'")
    
    if created_apps:
        print_success(f"\n{len(created_apps)} additional app(s) created: {', '.join(created_apps)}")
    else:
        print_info("No additional apps created.")


def configure_urls(project_path, project_name):
    """Configure URLs for DRF"""
    print_info("Configuring URLs...")
    
    # Create urls.py for api app
    api_urls_content = """from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HelloViewSet

router = DefaultRouter()
router.register(r'hello', HelloViewSet, basename='hello')

urlpatterns = [
    path('', include(router.urls)),
]
"""
    
    api_path = os.path.join(project_path, 'api')
    with open(os.path.join(api_path, 'urls.py'), 'w', encoding='utf-8') as f:
        f.write(api_urls_content)
    
    # Update main urls.py
    urls_path = os.path.join(project_path, project_name, 'urls.py')
    
    try:
        with open(urls_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Add import for include if not exists
        # Check specifically for the import line, not comments
        lines = content.split('\n')
        for i, line in enumerate(lines):
            # Find the actual import line (not in comments)
            if line.strip().startswith('from django.urls import') and 'include' not in line:
                # Add include to this specific line
                lines[i] = line.replace('import path', 'import path, include')
                content = '\n'.join(lines)
                break
        
        # Add API route (works with both 'admin/' and "admin/" quoting)
        if not re.search(r"^\s*path\(['\"]api/", content, flags=re.MULTILINE):
            content, n = re.subn(
                r"(path\(['\"]admin/['\"],\s*admin\.site\.urls\),)",
                r"\1\n    path('api/', include('api.urls')),",
                content
            )
            if n != 1:
                raise RuntimeError("could not find the admin/ route in urls.py")
        
        with open(urls_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print_success("URLs configured!")
        return True
    except Exception as e:
        print_error(f"Error configuring URLs: {e}")
        return False


def run_migrations(venv_path, project_path):
    """Run Django migrations"""
    print_info("Running Django migrations...")
    
    python_cmd = get_python_command(venv_path)
    manage_py = os.path.join(project_path, 'manage.py')
    
    result = run_command([python_cmd, manage_py, 'migrate'], cwd=project_path)
    
    if result:
        print_success("Migrations completed successfully!")
        return True
    else:
        print_error("Error running migrations!")
        return False


def create_requirements_txt(venv_path, project_path):
    """Create requirements.txt"""
    print_info("Creating requirements.txt...")
    
    python_cmd = get_python_command(venv_path)
    result = run_command([python_cmd, '-m', 'pip', 'freeze'], cwd=project_path)
    
    if result:
        write_file(os.path.join(project_path, 'requirements.txt'), result.stdout)
        print_success("requirements.txt created!")
        return True
    return False


def create_gitignore(project_path):
    """Create .gitignore file"""
    print_info("Creating .gitignore...")
    
    gitignore_content = """# Python
*.py[cod]
__pycache__/
*.so
*.egg
*.egg-info/
dist/
build/
venv/
env/
ENV/

# Django
*.log
db.sqlite3
db.sqlite3-journal
media/
staticfiles/

# Environment variables
.env
.env.bak*

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db
"""
    
    gitignore_path = os.path.join(project_path, '.gitignore')
    write_file(gitignore_path, gitignore_content)
    
    print_success(".gitignore created!")


def create_readme(project_path, project_name, docker_enabled=False):
    """Create README.md"""
    print_info("Creating README.md...")

    docker_section = ""
    docker_structure = ""
    if docker_enabled:
        docker_section = """
## Running with Docker

```bash
docker compose up --build
```

The app will be available at http://127.0.0.1:8000/
"""
        docker_structure = """- `Dockerfile` - Docker image definition
- `docker-compose.yml` - Docker Compose service definition
- `.dockerignore` - Files excluded from the Docker build context
"""

    readme_content = f"""# {project_name}

Django project with Django REST Framework automatically generated.

## Installation

1. Activate virtual environment:
   - Windows: `venv\\Scripts\\activate`
   - Linux/Mac: `source venv/bin/activate`

2. Install dependencies (if not already installed):
   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables:
   - Copy `.env.example` to `.env` (already done during setup)
   - Update `.env` with your specific settings if needed

## Running

```bash
python manage.py runserver
```
{docker_section}
## API Endpoints

- Admin: http://127.0.0.1:8000/admin/
- API Root: http://127.0.0.1:8000/api/
- Hello API: http://127.0.0.1:8000/api/hello/
- Status Check: http://127.0.0.1:8000/api/hello/status/

## Structure

- `{project_name}/` - Main settings
- `api/` - Sample app with API
- `venv/` - Virtual environment
- `.env` - Environment variables (SECRET_KEY, DEBUG, etc.)
- `.env.example` - Template for environment variables
- `manage.py` - Django management script
{docker_structure}
## Development

To create a superuser:
```bash
python manage.py createsuperuser
```

To create a new app:
```bash
python manage.py startapp app_name
```

## Environment Variables

The project uses python-dotenv to load environment variables from `.env` file:
- `SECRET_KEY` - Django secret key (auto-generated)
- `DEBUG` - Debug mode (True/False)
- `ALLOWED_HOSTS` - Comma-separated list of allowed hosts
- `CORS_ALLOWED_ORIGINS` - Comma-separated list of allowed origins when `DEBUG` is off

Add more variables as needed for your project.
"""
    
    write_file(os.path.join(project_path, 'README.md'), readme_content)
    
    print_success("README.md created!")


def check_docker_installed():
    """Check if Docker is installed and available"""
    result = subprocess.run(
        'docker --version',
        shell=True,
        capture_output=True,
        text=True,
        check=False
    )
    return result.returncode == 0


def check_docker_compose_installed():
    """Check if Docker Compose (plugin or standalone) is available"""
    result = subprocess.run(
        'docker compose version',
        shell=True,
        capture_output=True,
        text=True,
        check=False
    )
    if result.returncode == 0:
        return True

    result = subprocess.run(
        'docker-compose --version',
        shell=True,
        capture_output=True,
        text=True,
        check=False
    )
    return result.returncode == 0


def detect_linux_package_manager():
    """Detect the Linux distro's package manager"""
    for pm in ('apt-get', 'dnf', 'yum', 'pacman', 'zypper'):
        result = subprocess.run(
            f'command -v {pm}',
            shell=True,
            capture_output=True,
            text=True,
            check=False
        )
        if result.returncode == 0:
            return pm
    return None


def print_docker_install_instructions():
    """Print instructions on how to install Docker for the current OS"""
    system = platform.system()

    print_header("Docker Installation Instructions")

    if system == 'Linux':
        pm = detect_linux_package_manager()
        print_info("Recommended: use Docker's official convenience script.")
        print("  curl -fsSL https://get.docker.com -o get-docker.sh")
        print("  sudo sh get-docker.sh")
        print("  sudo usermod -aG docker $USER   # then log out/in\n")

        if pm == 'apt-get':
            print_info("Or manually with apt (Debian/Ubuntu):")
            print("  sudo apt-get update")
            print("  sudo apt-get install -y docker.io docker-compose-plugin")
        elif pm in ('dnf', 'yum'):
            print_info(f"Or manually with {pm} (Fedora/RHEL/CentOS):")
            print(f"  sudo {pm} install -y docker docker-compose-plugin")
        elif pm == 'pacman':
            print_info("Or manually with pacman (Arch):")
            print("  sudo pacman -S docker docker-compose")
        elif pm == 'zypper':
            print_info("Or manually with zypper (openSUSE):")
            print("  sudo zypper install docker docker-compose")

        print("\nAfter installing, start and enable the service:")
        print("  sudo systemctl enable --now docker")

    elif system == 'Darwin':
        print_info("Install Docker Desktop for Mac:")
        print("  https://www.docker.com/products/docker-desktop/")
        print_info("Or via Homebrew:")
        print("  brew install --cask docker")

    elif system == 'Windows':
        print_info("Install Docker Desktop for Windows:")
        print("  https://www.docker.com/products/docker-desktop/")
        print_info("Or via winget:")
        print("  winget install Docker.DockerDesktop")
        print_warning("WSL2 must be enabled for Docker Desktop to work.")

    else:
        print_info("Visit https://docs.docker.com/get-docker/ for instructions.")

    print()


def ensure_docker_available():
    """Check Docker/Compose presence and guide the user if missing"""
    print_header("Checking Docker")

    docker_ok = check_docker_installed()
    compose_ok = check_docker_compose_installed() if docker_ok else False

    if docker_ok:
        print_success("Docker is installed!")
    else:
        print_warning("Docker was not found on this system.")

    if docker_ok and compose_ok:
        print_success("Docker Compose is installed!")
    elif docker_ok and not compose_ok:
        print_warning("Docker Compose was not found.")

    if not docker_ok or not compose_ok:
        print_docker_install_instructions()

    return docker_ok and compose_ok


def create_dockerfile(project_path):
    """Create a Dockerfile for the Django project"""
    print_info("Creating Dockerfile...")

    dockerfile_content = """FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \\
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \\
    && pip install --no-cache-dir -r requirements.txt

# Run as an unprivileged user instead of root
RUN useradd --create-home --uid 1000 appuser
COPY --chown=appuser:appuser . .
USER appuser

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
"""

    write_file(os.path.join(project_path, 'Dockerfile'), dockerfile_content)

    print_success("Dockerfile created!")


def create_docker_compose(project_path, project_name):
    """Create a docker-compose.yml for the Django project (SQLite, single web service)"""
    print_info("Creating docker-compose.yml...")

    compose_content = f"""services:
  web:
    build: .
    container_name: {project_name}_web
    command: python manage.py runserver 0.0.0.0:8000
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    env_file:
      - .env
"""

    write_file(os.path.join(project_path, 'docker-compose.yml'), compose_content)

    print_success("docker-compose.yml created!")


def create_dockerignore(project_path):
    """Create .dockerignore file"""
    print_info("Creating .dockerignore...")

    dockerignore_content = """venv/
env/
ENV/
__pycache__/
*.pyc
*.pyo
.git/
.gitignore
.env
.env.bak*
db.sqlite3
db.sqlite3-journal
media/
staticfiles/
.vscode/
.idea/
*.swp
*.swo
"""

    write_file(os.path.join(project_path, '.dockerignore'), dockerignore_content)

    print_success(".dockerignore created!")


def setup_docker(project_path, project_name):
    """Ask the user whether to set up Docker support and generate the needed files"""
    print_header("Docker Setup")

    want_docker = input("Do you want to set up Docker for this project? (yes/no): ").strip().lower()

    if want_docker not in ['yes', 'y']:
        print_info("Skipping Docker setup.")
        return False

    docker_ready = ensure_docker_available()

    create_dockerfile(project_path)
    create_docker_compose(project_path, project_name)
    create_dockerignore(project_path)

    if docker_ready:
        print_success("Docker files created! You can now run: docker compose up --build")
    else:
        print_warning("Docker files created, but Docker itself isn't installed yet.")
        print_info("Install Docker using the instructions above, then run: docker compose up --build")

    return True


def check_vscode_installed():
    """Check if VS Code is installed"""
    try:
        # Try 'code' command
        result = subprocess.run(
            'code --version',
            shell=True,
            capture_output=True,
            text=True,
            check=False
        )
        if result.returncode == 0:
            return True
        return False
    except Exception:
        return False


def open_in_vscode(project_path):
    """Open project in VS Code in a new window"""
    print_info("Opening VS Code...")
    
    try:
        # Open in new window with -n flag
        result = subprocess.run(
            'code -n .',
            shell=True,
            cwd=project_path,
            check=False
        )
        
        if result.returncode == 0:
            print_success("VS Code opened successfully!")
            return True
        else:
            print_warning("Could not open VS Code automatically.")
            return False
    except Exception as e:
        print_warning(f"Could not open VS Code: {e}")
        return False


def main():
    """Main function"""
    print_header("Django + DRF Setup Wizard")
    
    print("This script will create a complete Django project with:")
    print("  • Virtual environment")
    print("  • Django and Django REST Framework")
    print("  • python-dotenv for environment variables")
    print("  • .env file with secure configuration")
    print("  • Sample API app")
    print("  • Complete configuration")
    print("  • Migrations run")
    print("  • Optional Docker setup (Dockerfile, docker-compose.yml)")
    print()
    
    # 1. Check Python
    if not check_python_version():
        sys.exit(1)
    
    # 2. Get installation path
    install_path = get_valid_path()
    
    # 3. Get project name
    project_name = get_project_name()
    
    # 4. Use install_path as project directory (don't create extra folder)
    project_path = os.path.abspath(install_path)
    
    # Check if path is not empty
    if os.listdir(project_path):
        print_warning(f"Directory '{project_path}' is not empty!")
        print_info("Existing files that the wizard needs to replace (such as README.md or .env) are kept as .bak copies.")
        proceed = input("Do you want to continue and create the project here? (yes/no): ").strip().lower()
        if proceed not in ['yes', 'y']:
            print_info("Cancelled by user.")
            sys.exit(0)
    
    print_success(f"Project will be created in: {project_path}")
    
    # 5. Create virtual environment
    print_header("Setting up virtual environment")
    venv_path = create_virtual_environment(project_path)
    if not venv_path:
        sys.exit(1)
    
    # 6. Install packages
    print_header("Installing dependencies")
    if not install_packages(venv_path, project_path):
        sys.exit(1)
    
    # 7. Create Django project
    print_header("Creating Django project")
    if not create_django_project(venv_path, project_path, project_name):
        sys.exit(1)
    
    # Steps that fail are collected here, so we never report a false success
    problems = []
    
    # 8. Configure settings
    print_header("Configuring DRF")
    if not configure_settings(project_path, project_name):
        problems.append("settings.py could not be configured")
    
    # 9. Create .env file
    create_env_file(project_path, project_name)
    
    # 10. Create sample app
    sample_ok = create_sample_app(venv_path, project_path, project_name)
    if not sample_ok:
        problems.append("sample 'api' app was not created")
    
    # 11. Create additional apps (if user wants)
    create_additional_apps(venv_path, project_path, project_name)
    
    # 12. Configure URLs (only when the sample app exists, otherwise include('api.urls') breaks the project)
    if sample_ok and not configure_urls(project_path, project_name):
        problems.append("URLs could not be configured")
    
    # 13. Run migrations
    print_header("Running migrations")
    if not run_migrations(venv_path, project_path):
        problems.append("migrations failed")
    
    # 14. Create helper files
    print_header("Creating helper files")
    if not create_requirements_txt(venv_path, project_path):
        problems.append("requirements.txt could not be created")
    create_gitignore(project_path)

    # 15. Optional Docker setup
    docker_enabled = setup_docker(project_path, project_name)
    create_readme(project_path, project_name, docker_enabled)

    # 16. Final summary
    if problems:
        print_header("⚠ Setup finished with problems")
        for problem in problems:
            print_error(problem)
        print_info(f"Project files are in: {project_path}")
        sys.exit(1)
    
    print_header("✓ Setup complete!")
    print(f"Project '{project_name}' was created successfully!\n")
    print(f"Location: {project_path}\n")
    
    print("To get started:")
    print(f"  1. cd {project_path}")
    if platform.system() == 'Windows':
        print(f"  2. venv\\Scripts\\activate")
    else:
        print(f"  2. source venv/bin/activate")
    print(f"  3. python manage.py runserver")
    print()
    
    # 17. Ask if they want to open in VS Code
    if check_vscode_installed():
        open_vscode = input("Do you want to open this project in VS Code (new window)? (yes/no): ").strip().lower()

        if open_vscode in ['yes', 'y']:
            open_in_vscode(project_path)
            print()

        print_success("Setup completed successfully! Good luck with your project!")
    else:
        print_info("VS Code not found. You can open the project manually.")
        print_success("Setup completed successfully! Good luck with your project!")


def cli():
    """Entry point for both the script and the installed command"""
    try:
        main()
    except KeyboardInterrupt:
        print_info("\n\nSetup cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print_error(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    cli()
