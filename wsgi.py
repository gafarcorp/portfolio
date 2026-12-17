"""Entry point.

Production (gunicorn):  gunicorn wsgi:app
Local development:      python wsgi.py
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=app.config["DEBUG"])
