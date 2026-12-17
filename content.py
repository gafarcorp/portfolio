"""Loading and localizing the site content.

Content lives in plain JSON files so it can be edited without touching Python:

* ``content/site.json``      : identity, links, availability, skills (language-neutral)
* ``content/projects.json``  : featured projects, with ``en`` / ``fr`` text blocks
* ``translations/<lang>.json``: every interface string and the biography text

Files are re-read automatically when they change on disk.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)

_MISSING = object()
_cache: dict[Path, tuple[float, Any]] = {}


def load_json(path: Path) -> Any:
    """Read a JSON file, caching the result until the file's mtime changes."""
    mtime = path.stat().st_mtime
    cached = _cache.get(path)
    if cached and cached[0] == mtime:
        return cached[1]
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    _cache[path] = (mtime, data)
    return data


def lookup(tree: Any, dotted_key: str) -> Any:
    """Walk a nested dict/list with a dotted key such as ``hero.cta_cv`` or ``about.paragraphs.0``."""
    node = tree
    for part in dotted_key.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, list) and part.isdigit() and int(part) < len(node):
            node = node[int(part)]
        else:
            return _MISSING
    return node


def pick(value: Any, lang: str, default_lang: str = "en") -> Any:
    """Return ``value[lang]`` when value is a ``{"en": ..., "fr": ...}`` dict, otherwise value itself."""
    if isinstance(value, dict) and (lang in value or default_lang in value):
        return value.get(lang, value.get(default_lang))
    return value


class Content:
    """Gives templates and views access to the site content in a given language."""

    def __init__(self, content_dir: Path, translations_dir: Path, default_lang: str = "en"):
        self.content_dir = Path(content_dir)
        self.translations_dir = Path(translations_dir)
        self.default_lang = default_lang

    # -- raw data -----------------------------------------------------------
    def site(self) -> dict:
        return load_json(self.content_dir / "site.json")

    def translations(self, lang: str) -> dict:
        return load_json(self.translations_dir / f"{lang}.json")

    # -- translation helper -------------------------------------------------
    def translate(self, lang: str, key: str, **kwargs: Any) -> Any:
        """Translate ``key``; fall back to the default language, then to the key itself."""
        value = lookup(self.translations(lang), key)
        if value is _MISSING:
            log.warning("Missing translation %r for language %r", key, lang)
            value = lookup(self.translations(self.default_lang), key)
        if value is _MISSING:
            return key
        if kwargs and isinstance(value, str):
            return value.format(**kwargs)
        return value

    # -- skills -------------------------------------------------------------
    def skills(self, lang: str) -> list[dict]:
        result = []
        for category in self.site()["skills"]:
            result.append(
                {
                    "id": category["id"],
                    "icon": category["icon"],
                    "label": self.translate(lang, f"skills.categories.{category['id']}"),
                    "items": [pick(item, lang, self.default_lang) for item in category["items"]],
                }
            )
        return result

    # -- projects -----------------------------------------------------------
    def projects(self, lang: str, static_dir: Path) -> list[dict]:
        raw = load_json(self.content_dir / "projects.json")
        projects = []
        for index, item in enumerate(raw):
            text = item.get(lang) or item[self.default_lang]
            project = {
                "slug": item["slug"],
                "icon": item.get("icon", "bi-braces"),
                "repo": item.get("repo", ""),
                "demo": item.get("demo", ""),
                "paper": item.get("paper", ""),
                "tech": item.get("tech", []),
                "featured": index == 0,
                "image": find_image(static_dir, "img/projects", item["slug"], PROJECT_EXTS, "svg"),
            }
            project.update(text)
            projects.append(project)
        return projects


PROJECT_EXTS = ("webp", "png", "jpg", "jpeg", "svg")
PROFILE_EXTS = ("webp", "jpg", "jpeg", "png")


def find_image(static_dir: Path, folder: str, stem: str, exts: tuple[str, ...], fallback_ext: str) -> str | None:
    """Return the static path of the first existing ``<folder>/<stem>.<ext>``.

    This is what lets you add or replace a photo by simply dropping a file in
    ``static/img``: no code or JSON change needed.
    """
    for ext in exts:
        candidate = Path(static_dir) / folder / f"{stem}.{ext}"
        if candidate.is_file():
            return f"{folder}/{stem}.{ext}"
    return None
