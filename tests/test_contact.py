import re
from unittest import mock

import pytest

VALID = {"name": "Ada Lovelace", "email": "ada@example.org", "topic": "freelance",
         "message": "Hello, I have a machine learning project for you.", "fax": ""}


def form_payload(client, lang="en", **override):
    """GET the page like a browser (CSRF token + signed form token), then build a POST body."""
    html = client.get(f"/{lang}/").get_data(as_text=True)
    token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', html).group(1)
    ft = re.search(r'name="ft"[^>]*value="([^"]+)"', html).group(1)
    return {**VALID, "csrf_token": token, "ft": ft, **override}


@pytest.fixture()
def sent():
    with mock.patch("routes.send_contact_email") as send:
        yield send


@pytest.fixture()
def secure_client(app):
    app.config["WTF_CSRF_ENABLED"] = True
    return app.test_client()


def test_valid_submission_sends_mail(secure_client, sent):
    r = secure_client.post("/en/contact", data=form_payload(secure_client))
    assert r.status_code == 302 and r.headers["Location"].endswith("#contact")
    sent.assert_called_once()
    kwargs = sent.call_args.kwargs
    assert kwargs["recipient"] == "gafarbadana@outlook.com" and kwargs["email"] == "ada@example.org"


def test_success_message_in_french(secure_client, sent):
    r = secure_client.post("/fr/contact", data=form_payload(secure_client, "fr"), follow_redirects=True)
    assert "Votre message a bien été envoyé" in r.get_data(as_text=True)


def test_validation_errors_are_translated(secure_client, sent):
    r = secure_client.post("/fr/contact", data=form_payload(secure_client, "fr", name="", email="not-an-email", message="court"))
    body = r.get_data(as_text=True)
    assert r.status_code == 400
    assert "Veuillez saisir votre nom." in body and "adresse e-mail valide" in body and "entre 10 et 3000" in body
    sent.assert_not_called()


def test_errors_in_english(secure_client, sent):
    r = secure_client.post("/en/contact", data=form_payload(secure_client, email="bad"))
    assert "valid email" in r.get_data(as_text=True)


def test_invalid_topic_rejected(secure_client, sent):
    r = secure_client.post("/en/contact", data=form_payload(secure_client, topic="hack"))
    assert r.status_code == 400 and sent.call_count == 0


def test_header_injection_blocked(secure_client, sent):
    r = secure_client.post("/en/contact", data=form_payload(secure_client, name="Bob\r\nBcc: x@y.z"))
    assert r.status_code == 400 and sent.call_count == 0


def test_honeypot_sends_nothing(secure_client, sent):
    r = secure_client.post("/en/contact", data=form_payload(secure_client, fax="http://spam"))
    assert r.status_code == 302
    sent.assert_not_called()


def test_missing_csrf_token_rejected(secure_client, sent):
    payload = form_payload(secure_client)
    payload.pop("csrf_token")
    r = secure_client.post("/en/contact", data=payload)
    assert r.status_code == 400 and sent.call_count == 0


def test_too_fast_submission_rejected(app, sent):
    app.config.update(WTF_CSRF_ENABLED=True, FORM_MIN_SECONDS=60)
    client = app.test_client()
    r = client.post("/en/contact", data=form_payload(client))
    assert r.status_code == 400 and sent.call_count == 0


def test_forged_form_token_rejected(secure_client, sent):
    r = secure_client.post("/en/contact", data=form_payload(secure_client, ft="forged"))
    assert r.status_code == 400 and sent.call_count == 0


def test_mail_failure_is_reported_not_crashed(secure_client):
    from mailer import MailError
    with mock.patch("routes.send_contact_email", side_effect=MailError("boom")):
        r = secure_client.post("/en/contact", data=form_payload(secure_client))
    assert r.status_code == 502 and "could not be sent" in r.get_data(as_text=True)


def test_form_degrades_when_mail_not_configured(app):
    app.config.update(WTF_CSRF_ENABLED=True, MAIL_SERVER="", MAIL_USERNAME="", MAIL_PASSWORD="")
    client = app.test_client()
    r = client.post("/en/contact", data=form_payload(client))
    assert r.status_code == 503 and "gafarbadana@outlook.com" in r.get_data(as_text=True)


def test_rate_limit_blocks_after_five_messages_per_hour():
    """Uses a dedicated app: the limiter reads its on/off setting when the app is created."""
    from app import create_app
    app = create_app({"TESTING": True, "RATELIMIT_ENABLED": True, "FORM_MIN_SECONDS": 0,
                      "MAIL_SERVER": "s", "MAIL_USERNAME": "u", "MAIL_PASSWORD": "p"})
    client = app.test_client()
    with mock.patch("routes.send_contact_email"):
        codes = [client.post("/en/contact", data=form_payload(client)).status_code for _ in range(7)]
    assert codes[:5] == [302] * 5 and codes[5:] == [429, 429]


# ---------------------------------------------------------------- mail providers (no network: urlopen is mocked)
CFG = {"MAIL_API_KEY": "key123", "MAIL_SENDER": "Portfolio <onboarding@resend.dev>", "MAIL_PROVIDER": "resend"}
ARGS = dict(recipient="me@example.org", name="Ada", email="ada@example.org", topic="freelance", message="Hello there!", lang="en")


def _fake_response(status=200):
    resp = mock.MagicMock()
    resp.status = status
    resp.__enter__.return_value = resp
    return resp


def test_resend_request_shape():
    import json
    import mailer
    with mock.patch("mailer.urllib.request.urlopen", return_value=_fake_response()) as urlopen:
        mailer.send_contact_email(CFG, **ARGS)
    request = urlopen.call_args.args[0]
    body = json.loads(request.data)
    assert request.full_url == mailer.RESEND_URL
    assert request.get_header("Authorization") == "Bearer key123"
    assert body["to"] == ["me@example.org"] and body["reply_to"] == "ada@example.org" and "Hello there!" in body["text"]


def test_brevo_request_shape():
    import json
    import mailer
    cfg = {**CFG, "MAIL_PROVIDER": "brevo", "MAIL_SENDER": "me@example.org"}
    with mock.patch("mailer.urllib.request.urlopen", return_value=_fake_response()) as urlopen:
        mailer.send_contact_email(cfg, **ARGS)
    request = urlopen.call_args.args[0]
    body = json.loads(request.data)
    assert request.get_header("Api-key") == "key123"
    assert body["replyTo"]["email"] == "ada@example.org" and body["to"] == [{"email": "me@example.org"}]


def test_http_error_becomes_mailerror():
    import io
    import urllib.error
    import mailer
    err = urllib.error.HTTPError("u", 403, "Forbidden", {}, io.BytesIO(b"bad key"))
    with mock.patch("mailer.urllib.request.urlopen", side_effect=err):
        with pytest.raises(mailer.MailError, match="403"):
            mailer.send_contact_email(CFG, **ARGS)


def test_network_error_becomes_mailerror():
    import urllib.error
    import mailer
    with mock.patch("mailer.urllib.request.urlopen", side_effect=urllib.error.URLError("down")):
        with pytest.raises(mailer.MailError):
            mailer.send_contact_email(CFG, **ARGS)


def test_mail_configured_per_provider():
    from mailer import mail_configured
    assert mail_configured(CFG)
    assert not mail_configured({**CFG, "MAIL_API_KEY": ""})
    assert not mail_configured({"MAIL_PROVIDER": "smtp"})
    assert mail_configured({"MAIL_PROVIDER": "smtp", "MAIL_SERVER": "s", "MAIL_USERNAME": "u", "MAIL_PASSWORD": "p"})
    assert not mail_configured({"MAIL_PROVIDER": "nope"})
