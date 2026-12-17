"""Contact form definition.

Validation messages are *codes* (for example ``name_len``). The route translates
them with ``contact.errors.<code>`` so each language gets a natural message.
"""
from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import HiddenField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, ValidationError

TOPICS = ("freelance", "fulltime", "onsite", "other")


def _strip(value):
    return value.strip() if isinstance(value, str) else value


def _no_line_breaks(_form, field):
    """Reject line breaks in single-line fields (blocks email header injection)."""
    if field.data and any(ch in field.data for ch in "\r\n"):
        raise ValidationError("name_len")


class ContactForm(FlaskForm):
    name = StringField(
        validators=[
            DataRequired(message="name_required"),
            Length(min=2, max=100, message="name_len"),
            _no_line_breaks,
        ],
        filters=[_strip],
    )
    email = StringField(
        validators=[
            DataRequired(message="email_required"),
            Length(max=254, message="email_invalid"),
            Email(message="email_invalid"),
        ],
        filters=[_strip],
    )
    topic = SelectField(
        choices=list(TOPICS),
        validators=[DataRequired(message="topic_invalid")],
    )
    message = TextAreaField(
        validators=[
            DataRequired(message="message_required"),
            Length(min=10, max=3000, message="message_len"),
        ],
        filters=[_strip],
    )
    # Spam protection 1: honeypot. Real visitors never see or fill this field.
    # (Named "fax" rather than "website" so browser autofill leaves it alone.)
    fax = StringField()
    # Spam protection 2: signed render timestamp (a bot posting instantly is rejected).
    ft = HiddenField()
