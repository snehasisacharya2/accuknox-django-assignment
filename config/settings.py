from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
# This project is a local test/demo, not a deployed application.
SECRET_KEY = "django-insecure-local-assignment-only"
INSTALLED_APPS = ["assignment.apps.AssignmentConfig"]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    },
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
