"""Flask extensions, created once and attached to the app in ``create_app``.

CSRF protection is provided per form by Flask-WTF (see ``forms.py``)."""
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
