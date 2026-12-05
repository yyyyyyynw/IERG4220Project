"""WSGI entry point for container and platform deployments.

    gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 8 wsgi:app

One process is intentional: AuthLab uses SQLite in WAL mode, so writes are
serialised inside the process while threads handle concurrent requests.
"""
from authlab import create_app

app = create_app()
