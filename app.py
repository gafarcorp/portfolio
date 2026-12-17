"""Application factory: wires configuration, content, extensions, hooks and routes."""
from __future__ import annotations

import logging
import time
from datetime import date

from flask import Flask, g, render_template, request, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

from config import load_config
from content import Content, pick
from extensions import limiter

CSP = (
    "default-src 'self'; img-src 'self' data:; font-src 'self'; style-src 'self'; "
    "script-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; "
    "frame-ancestors 'none'"
)


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(load_config())
    if test_config:
        app.config.update(test_config)

    logging.basicConfig(level=logging.INFO if not app.debug else logging.DEBUG)

    app.extensions["content"] = Content(
        app.config["CONTENT_DIR"], app.config["TRANSLATIONS_DIR"], app.config["DEFAULT_LANG"]
    )
    app.config["ASSET_VERSION"] = str(int(time.time()))

    # Trust one proxy hop (Render, Koyeb, PythonAnywhere...) for scheme, host and client IP.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    limiter.init_app(app)

    from routes import bp  # imported here to avoid circular imports

    app.register_blueprint(bp)
    register_hooks(app)
    register_error_handlers(app)
    return app


def detect_language(app: Flask) -> str:
    """Language for pages that are not under /<lang>/ (errors, files)."""
    supported = app.config["SUPPORTED_LANGS"]
    first_segment = request.path.strip("/").split("/", 1)[0]
    if first_segment in supported:
        return first_segment
    cookie = request.cookies.get("lang")
    if cookie in supported:
        return cookie
    return app.config["DEFAULT_LANG"]


def register_hooks(app: Flask) -> None:
    @app.before_request
    def ensure_language():
        if not g.get("lang"):
            g.lang = detect_language(app)

    @app.context_processor
    def template_globals():
        lang = g.get("lang") or app.config["DEFAULT_LANG"]
        content: Content = app.extensions["content"]
        langs = app.config["SUPPORTED_LANGS"]

        def t(key: str, **kwargs):
            return content.translate(lang, key, **kwargs)

        def tr(value):
            return pick(value, lang, app.config["DEFAULT_LANG"])

        def switch_url(code: str) -> str:
            """Same page in another language (falls back to the home page)."""
            if request.endpoint == "main.project" and request.view_args:
                return url_for("main.project", lang=code, slug=request.view_args["slug"])
            return url_for("main.home", lang=code)

        site = content.site()
        return {
            "t": t,
            "tr": tr,
            "lang": lang,
            "langs": langs,
            "switch_url": switch_url,
            "site": site,
            "current_year": date.today().year,
            "asset_v": app.config["ASSET_VERSION"],
            "site_url": app.config["SITE_URL"],
            "cv_url": lambda code: url_for("main.cv", code=code),
            "locale_names": {"en": "EN", "fr": "FR"},
        }

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        response.headers.setdefault("Content-Security-Policy", CSP)
        if app.config["APP_ENV"] == "production" and request.is_secure:
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        return response

    @app.after_request
    def remember_language(response):
        """Keep the visitor's chosen language between visits."""
        lang = g.get("lang")
        if (
            lang
            and request.endpoint
            and request.endpoint in {"main.home", "main.project"}
            and response.status_code < 400
            and request.cookies.get("lang") != lang
        ):
            response.set_cookie(
                "lang", lang, max_age=60 * 60 * 24 * 365, samesite="Lax",
                secure=app.config["APP_ENV"] == "production", httponly=True,
            )
        return response


def register_error_handlers(app: Flask) -> None:
    def render_error(code: int):
        if not g.get("lang"):
            g.lang = detect_language(app)
        content: Content = app.extensions["content"]
        t = content.translate
        title = t(g.lang, f"errors.{code}_title")
        seo = {
            "title": f"{title} | {t(g.lang, 'meta.project_suffix')}",
            "description": t(g.lang, f"errors.{code}_text"),
            "noindex": True,
            "alternates": {},
        }
        return render_template("error.html", seo=seo, code=code, heading=title, text=t(g.lang, f"errors.{code}_text")), code

    @app.errorhandler(404)
    def not_found(_error):
        return render_error(404)

    @app.errorhandler(429)
    def too_many(_error):
        return render_error(429)

    @app.errorhandler(500)
    def server_error(_error):
        return render_error(500)

