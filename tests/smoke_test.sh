#!/usr/bin/env bash
# End-to-end smoke test: runs the wizard non-interactively, then checks the generated project.
# Set WIZARD_CMD to test an installed command instead of the script.
set -euo pipefail

if [ -n "${WIZARD_CMD:-}" ]; then
  WIZARD=("$WIZARD_CMD")
else
  WIZARD=(python3 "$(cd "$(dirname "$0")/.." && pwd)/django_setup_wizard.py")
fi
WORK="$(mktemp -d)"
trap 'kill "${SERVER_PID:-}" 2>/dev/null || true; rm -rf "$WORK"' EXIT

PROJECT="$WORK/demo"
PORT=8765

# Answers, in order:
#   path, "create it?" yes, project name "api" (must be rejected), then "demo_api",
#   additional apps yes, app "shop", Enter to finish, Docker yes, VS Code no (asked only if installed)
printf '%s\ny\napi\ndemo_api\ny\nshop\n\ny\nn\n' "$PROJECT" | "${WIZARD[@]}" | tee "$WORK/wizard.log"

grep -q "'api' may cause conflicts" "$WORK/wizard.log" || { echo "FAIL: project name 'api' was not rejected"; exit 1; }

cd "$PROJECT"
PY="venv/bin/python"

echo "--- manage.py check"
"$PY" manage.py check

echo "--- generated files"
for f in .env .env.example requirements.txt .gitignore README.md Dockerfile docker-compose.yml .dockerignore api/urls.py shop/apps.py; do
  test -f "$f" || { echo "FAIL: missing $f"; exit 1; }
done
grep -q "^USER appuser" Dockerfile || { echo "FAIL: Dockerfile runs as root"; exit 1; }

echo "--- settings read from .env"
grep -q "django-insecure" demo_api/settings.py && { echo "FAIL: insecure SECRET_KEY fallback present"; exit 1; }
"$PY" -c "
import os, django
os.environ['DJANGO_SETTINGS_MODULE'] = 'demo_api.settings'
django.setup()
from django.conf import settings
assert settings.DEBUG is True, settings.DEBUG
assert settings.ALLOWED_HOSTS == ['localhost', '127.0.0.1'], settings.ALLOWED_HOSTS
assert 'shop' in settings.INSTALLED_APPS
print('settings OK')
"

echo "--- project refuses to start without SECRET_KEY"
mv .env .env.bak
if SECRET_KEY= "$PY" manage.py check >/dev/null 2>&1; then echo "FAIL: started without SECRET_KEY"; exit 1; fi
mv .env.bak .env

echo "--- API endpoints"
"$PY" manage.py runserver "$PORT" --noreload >/dev/null 2>&1 &
SERVER_PID=$!
for _ in $(seq 1 30); do curl -sf "http://127.0.0.1:$PORT/api/" >/dev/null && break; sleep 1; done

curl -sf "http://127.0.0.1:$PORT/api/hello/" | tee /dev/stderr | grep -q '"message"'
echo
curl -sf "http://127.0.0.1:$PORT/api/hello/status/" | tee /dev/stderr | grep -q '"operational"'
echo

echo "ALL CHECKS PASSED"
