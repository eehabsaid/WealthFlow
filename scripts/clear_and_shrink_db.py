import os
import sys
from pathlib import Path
import django

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "wealthflow.settings")
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute('DELETE FROM "axes_accesslog"')
    cursor.execute('DELETE FROM "core_aiattachment"')
    cursor.execute('DELETE FROM "django_session"')
    cursor.execute('DELETE FROM "core_documentationexecution"')
print("Access log, AI attachments and sessions deleted.")

# Compact SQLite database
connection.ensure_connection()
connection.connection.isolation_level = None

with connection.cursor() as cursor:
    cursor.execute("VACUUM")

print("SQLite database compacted successfully.")