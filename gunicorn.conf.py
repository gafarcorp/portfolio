"""Gunicorn settings for production (Render, Koyeb, Railway-style hosts).

One worker with several threads is plenty for a portfolio, fits small free
instances (512 MB RAM) and keeps the in-memory rate limiter accurate (with
several workers each one would count separately).
"""
import os

bind = f"0.0.0.0:{os.getenv('PORT', '10000')}"
workers = int(os.getenv("WEB_CONCURRENCY", "1"))
threads = int(os.getenv("GUNICORN_THREADS", "4"))
timeout = 30
graceful_timeout = 20
keepalive = 5
accesslog = "-"
errorlog = "-"
forwarded_allow_ips = "*"  # the platform's proxy sits in front of us
