"""Sending the contact-form message.

Three providers, chosen with the ``MAIL_PROVIDER`` environment variable:

* ``smtp``   : any SMTP server (Gmail with an app password, Outlook, ...).
* ``resend`` : Resend HTTP API (works on hosts that block SMTP, such as Render's free tier).
* ``brevo``  : Brevo HTTP API (same advantage).

Credentials come only from environment variables (see ``config.py``).
"""
from __future__ import annotations

import json
import logging
import smtplib
import ssl
import urllib.error
import urllib.request
from email.message import EmailMessage

log = logging.getLogger(__name__)

RESEND_URL = "https://api.resend.com/emails"
BREVO_URL = "https://api.brevo.com/v3/smtp/email"


class MailError(Exception):
    """Raised when a message could not be delivered by any provider."""


def mail_configured(cfg) -> bool:
    """True when enough settings exist to send mail with the selected provider."""
    provider = cfg.get("MAIL_PROVIDER", "smtp")
    if provider == "smtp":
        return bool(cfg.get("MAIL_SERVER") and cfg.get("MAIL_USERNAME") and cfg.get("MAIL_PASSWORD"))
    if provider in {"resend", "brevo"}:
        return bool(cfg.get("MAIL_API_KEY") and cfg.get("MAIL_SENDER"))
    return False


def _subject(topic: str, name: str) -> str:
    return f"[Portfolio] {topic} - {name}"[:200]


def _body(name: str, email: str, topic: str, message: str, lang: str) -> str:
    return (
        "New message from the portfolio contact form\n"
        f"Name: {name}\nEmail: {email}\nTopic: {topic}\nSite language: {lang}\n\n{message}\n"
    )


def _post_json(url: str, headers: dict, payload: dict) -> None:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 "User-Agent": "portfolio-contact/1.0", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            if response.status >= 300:
                raise MailError(f"Mail API answered HTTP {response.status}")
    except urllib.error.HTTPError as exc:  # the body often explains the problem (bad key, unverified sender...)
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise MailError(f"Mail API answered HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, OSError) as exc:
        raise MailError(f"Mail API unreachable: {exc}") from exc


def _send_resend(cfg, recipient, subject, body, reply_to, name):
    _post_json(RESEND_URL, {"Authorization": f"Bearer {cfg['MAIL_API_KEY']}"}, {
        "from": cfg["MAIL_SENDER"], "to": [recipient], "subject": subject, "text": body, "reply_to": reply_to,
    })


def _send_brevo(cfg, recipient, subject, body, reply_to, name):
    _post_json(BREVO_URL, {"api-key": cfg["MAIL_API_KEY"]}, {
        "sender": {"name": "Portfolio", "email": cfg["MAIL_SENDER"]},
        "to": [{"email": recipient}],
        "replyTo": {"email": reply_to, "name": name},
        "subject": subject, "textContent": body,
    })


def _send_smtp(cfg, recipient, subject, body, reply_to, name):
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"], msg["Reply-To"] = subject, cfg["MAIL_SENDER"], recipient, reply_to
    msg.set_content(body)
    context = ssl.create_default_context()
    try:
        if cfg["MAIL_USE_SSL"]:
            server = smtplib.SMTP_SSL(cfg["MAIL_SERVER"], cfg["MAIL_PORT"], timeout=15, context=context)
        else:
            server = smtplib.SMTP(cfg["MAIL_SERVER"], cfg["MAIL_PORT"], timeout=15)
        with server:
            if cfg["MAIL_USE_TLS"] and not cfg["MAIL_USE_SSL"]:
                server.starttls(context=context)
            server.login(cfg["MAIL_USERNAME"], cfg["MAIL_PASSWORD"])
            server.send_message(msg)
    except (smtplib.SMTPException, OSError) as exc:
        raise MailError(f"SMTP failure: {exc}") from exc


PROVIDERS = {"smtp": _send_smtp, "resend": _send_resend, "brevo": _send_brevo}


def send_contact_email(cfg, *, recipient: str, name: str, email: str, topic: str, message: str, lang: str) -> None:
    """Send a contact message to ``recipient``. Raises ``MailError`` on any delivery problem."""
    sender = PROVIDERS.get(cfg.get("MAIL_PROVIDER", "smtp"))
    if sender is None:
        raise MailError(f"Unknown MAIL_PROVIDER {cfg.get('MAIL_PROVIDER')!r}")
    sender(cfg, recipient, _subject(topic, name), _body(name, email, topic, message, lang), email, name)
    log.info("Contact email sent (provider=%s, topic=%s, lang=%s)", cfg.get("MAIL_PROVIDER", "smtp"), topic, lang)
