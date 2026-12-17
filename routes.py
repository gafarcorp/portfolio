"""URL routes of the portfolio.

URL scheme (clean, language-prefixed):

    /                          -> redirects to /<language>/ (cookie, else English)
    /en/  /fr/                 -> home page in each language
    /en/projects/<slug>        -> project case study
    /<lang>/contact (POST)     -> contact form handler
    /cv/en  /cv/fr             -> CV PDF downloads
    /sitemap.xml /robots.txt /healthz
"""
from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from flask import (
    Blueprint,
    Response,
    abort,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from itsdangerous import BadData, URLSafeTimedSerializer

from content import PROFILE_EXTS, find_image
from extensions import limiter
from forms import ContactForm
from mailer import MailError, mail_configured, send_contact_email

log = logging.getLogger(__name__)
bp = Blueprint("main", __name__)

ERROR_FALLBACK = {
    "name": "name_required",
    "email": "email_invalid",
    "topic": "topic_invalid",
    "message": "message_len",
    "csrf_token": "csrf",
}
LOCALES = {"en": "en_US", "fr": "fr_FR"}


# --------------------------------------------------------------------------
# Language handling
# --------------------------------------------------------------------------
@bp.url_value_preprocessor
def pull_language(endpoint, values):
    """Move the ``<lang>`` part of the URL into ``g.lang`` (and 404 on unknown languages)."""
    if values and "lang" in values:
        lang = values.pop("lang")
        if lang not in current_app.config["SUPPORTED_LANGS"]:
            abort(404)
        g.lang = lang


@bp.url_defaults
def add_language(endpoint, values):
    """Let templates call ``url_for('main.home')`` without repeating the language."""
    if "lang" in values or not current_app.url_map.is_endpoint_expecting(endpoint, "lang"):
        return
    values["lang"] = g.get("lang") or current_app.config["DEFAULT_LANG"]


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def content():
    return current_app.extensions["content"]


def static_dir():
    return current_app.static_folder


def absolute(path: str) -> str:
    return current_app.config["SITE_URL"] + path


def alternates(endpoint: str, **values) -> dict[str, str]:
    """Absolute URL of the current page in every language (for hreflang and canonical)."""
    return {
        code: absolute(url_for(endpoint, lang=code, **values))
        for code in current_app.config["SUPPORTED_LANGS"]
    }


def profile_image() -> str:
    found = find_image(static_dir(), "img", "profile", PROFILE_EXTS, "svg")
    return found or "img/profile-placeholder.svg"


def has_real_profile_photo() -> bool:
    return profile_image() != "img/profile-placeholder.svg"


def seo(title: str, description: str, endpoint: str, og_type: str = "website", **values) -> dict:
    alts = alternates(endpoint, **values)
    return {
        "title": title,
        "description": description,
        "canonical": alts[g.lang],
        "alternates": alts,
        "og_type": og_type,
        "og_image": absolute(url_for("static", filename="img/og.png")),
        "locale": LOCALES[g.lang],
        "locale_alt": [LOCALES[c] for c in alts if c != g.lang],
        "noindex": False,
    }


def form_serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="contact-form")


def fresh_form_token() -> str:
    return form_serializer().dumps(int(time.time()))


def form_token_age(token: str | None) -> float | None:
    """Seconds since the form was rendered, or None if the token is missing/invalid/expired."""
    if not token:
        return None
    try:
        issued = form_serializer().loads(token, max_age=4 * 60 * 60)
    except BadData:
        return None
    return time.time() - int(issued)


KNOWN_ERROR_CODES = {
    "name_required", "name_len", "email_required", "email_invalid",
    "topic_invalid", "message_required", "message_len", "csrf",
}


def translated_errors(form: ContactForm) -> dict[str, list[str]]:
    """Map WTForms error codes to messages in the current language."""
    t = content().translate
    result: dict[str, list[str]] = {}
    for field_name, errors in form.errors.items():
        messages = []
        for code in errors:
            key = code if code in KNOWN_ERROR_CODES else ERROR_FALLBACK.get(field_name, "message_len")
            messages.append(t(g.lang, f"contact.errors.{key}"))
        result[field_name] = messages
    return result


def jsonld(lang: str, canonical: str) -> dict:
    site = content().site()
    t = content().translate
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": site["short_name"],
        "jobTitle": t(lang, "hero.role"),
        "description": t(lang, "meta.description"),
        "url": canonical,
        "email": f"mailto:{site['email']}",
        "sameAs": [site["github"], site["linkedin"]],
        "address": {"@type": "PostalAddress", "addressLocality": "Bangalore", "addressCountry": "IN"},
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": "JAIN (Deemed to be University)"},
            {"@type": "CollegeOrUniversity", "name": "University of Kara"},
        ],
        "knowsLanguage": ["fr", "en"],
        "knowsAbout": [
            "Machine learning", "Natural language processing", "Computer vision",
            "MLOps", "Python", "Cybersecurity",
        ],
    }
    if has_real_profile_photo():
        data["image"] = absolute(url_for("static", filename=profile_image(), v=current_app.config["ASSET_VERSION"]))
    return data


def render_home(form: ContactForm | None = None, status: int = 200):
    lang = g.lang
    t = content().translate
    form = form or ContactForm()
    form.ft.data = fresh_form_token()
    page_seo = seo(t(lang, "meta.title"), t(lang, "meta.description"), "main.home")
    html = render_template(
        "index.html",
        seo=page_seo,
        projects=content().projects(lang, static_dir()),
        skills=content().skills(lang),
        form=form,
        form_errors=translated_errors(form) if form.errors else {},
        topics=[(code, t(lang, f"contact.form.topics.{code}")) for code in ("freelance", "fulltime", "onsite", "other")],
        profile_image=profile_image(),
        jsonld=jsonld(lang, page_seo["canonical"]),
    )
    return html, status


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------
@bp.get("/")
def root():
    lang = request.cookies.get("lang")
    if lang not in current_app.config["SUPPORTED_LANGS"]:
        lang = current_app.config["DEFAULT_LANG"]
    return redirect(url_for("main.home", lang=lang), code=302)


@bp.get("/<lang>/")
def home():
    return render_home()


@bp.get("/<lang>/projects/<slug>")
def project(slug: str):
    lang = g.lang
    projects = content().projects(lang, static_dir())
    current = next((p for p in projects if p["slug"] == slug), None)
    if current is None:
        abort(404)
    t = content().translate
    suffix = t(lang, "meta.project_suffix")
    page_seo = seo(f"{current['title']} | {suffix}", current["tagline"], "main.project", og_type="article", slug=slug)
    return render_template(
        "project.html",
        seo=page_seo,
        project=current,
        others=[p for p in projects if p["slug"] != slug],
    )


@bp.get("/<lang>/contact")
def contact_get():
    """Visiting the POST-only URL directly just goes to the contact section."""
    return redirect(url_for("main.home", _anchor="contact"))


@bp.post("/<lang>/contact")
@limiter.limit("5 per hour;20 per day")
def contact():
    lang = g.lang
    cfg = current_app.config
    site = content().site()
    t = content().translate
    form = ContactForm()

    if not form.validate_on_submit():
        return render_home(form, 400)

    # Honeypot: silently accept so bots learn nothing, but send nothing.
    if form.fax.data:
        flash(t(lang, "contact.success"), "success")
        return redirect(url_for("main.home", _anchor="contact"))

    age = form_token_age(form.ft.data)
    if age is None or age < cfg["FORM_MIN_SECONDS"]:
        flash(t(lang, "contact.spam"), "danger")
        return render_home(form, 400)

    if not mail_configured(cfg):
        log.warning("Contact form used but SMTP is not configured.")
        flash(t(lang, "contact.unavailable", email=site["email"]), "danger")
        return render_home(form, 503)

    try:
        send_contact_email(
            cfg,
            recipient=cfg["CONTACT_RECIPIENT"] or site["email"],
            name=form.name.data,
            email=form.email.data,
            topic=form.topic.data,
            message=form.message.data,
            lang=lang,
        )
    except MailError:
        log.exception("Could not send the contact email")
        flash(t(lang, "contact.send_failed", email=site["email"]), "danger")
        return render_home(form, 502)

    flash(t(lang, "contact.success"), "success")
    return redirect(url_for("main.home", _anchor="contact"))


# --------------------------------------------------------------------------
# Files and machine-readable endpoints
# --------------------------------------------------------------------------
@bp.get("/cv/<code>")
def cv(code: str):
    files = content().site()["cv_files"]
    if code not in files:
        abort(404)
    return send_from_directory(
        current_app.config["CV_DIR"],
        files[code],
        as_attachment=True,
        download_name=files[code],
        mimetype="application/pdf",
        max_age=3600,
    )


@bp.get("/sitemap.xml")
def sitemap():
    langs = current_app.config["SUPPORTED_LANGS"]
    cfg = current_app.config
    newest = max(p.stat().st_mtime for p in (cfg["CONTENT_DIR"].glob("*.json")))
    lastmod = datetime.fromtimestamp(newest, tz=timezone.utc).date().isoformat()

    pages = [("main.home", {})]
    pages += [("main.project", {"slug": p["slug"]}) for p in content().projects("en", static_dir())]

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for endpoint, values in pages:
        alts = alternates(endpoint, **values)
        for code in langs:
            lines.append("  <url>")
            lines.append(f"    <loc>{escape(alts[code])}</loc>")
            lines.append(f"    <lastmod>{lastmod}</lastmod>")
            for alt_code, alt_url in alts.items():
                lines.append(f'    <xhtml:link rel="alternate" hreflang="{alt_code}" href="{escape(alt_url)}"/>')
            lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{escape(alts["en"])}"/>')
            lines.append("  </url>")
    lines.append("</urlset>")
    return Response("\n".join(lines), mimetype="application/xml")


@bp.get("/robots.txt")
def robots():
    body = f"User-agent: *\nAllow: /\n\nSitemap: {absolute('/sitemap.xml')}\n"
    return Response(body, mimetype="text/plain")


@bp.get("/healthz")
def healthz():
    return Response("ok", mimetype="text/plain")
