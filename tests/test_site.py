import json
import re
from pathlib import Path
from xml.etree import ElementTree

import pytest

ROOT = Path(__file__).resolve().parent.parent
SLUGS = [p["slug"] for p in json.loads((ROOT / "content" / "projects.json").read_text(encoding="utf-8"))]


# ---------------------------------------------------------------- pages / language
def test_root_redirects_to_english_by_default(client):
    r = client.get("/")
    assert r.status_code == 302 and r.headers["Location"].endswith("/en/")


def test_root_uses_language_cookie(client):
    client.set_cookie("lang", "fr")
    assert client.get("/").headers["Location"].endswith("/fr/")


@pytest.mark.parametrize("lang,html_lang,marker", [("en", 'lang="en"', "View my projects"), ("fr", 'lang="fr"', "Voir mes projets")])
def test_home_in_each_language(client, lang, html_lang, marker):
    r = client.get(f"/{lang}/")
    body = r.get_data(as_text=True)
    assert r.status_code == 200 and html_lang in body and marker in body
    for section in ("about", "skills", "projects", "experience", "availability", "contact"):
        assert f'id="{section}"' in body


def test_languages_are_not_mixed(client):
    en = client.get("/en/").get_data(as_text=True)
    fr = client.get("/fr/").get_data(as_text=True)
    assert "Voir mes projets" not in en and "Disponibilité professionnelle" not in en
    assert "View my projects" not in fr and "Professional availability" not in fr


def test_language_switcher_keeps_page(client):
    body = client.get(f"/en/projects/{SLUGS[0]}").get_data(as_text=True)
    assert f'href="/fr/projects/{SLUGS[0]}"' in body


def test_language_cookie_set_after_visit(client):
    r = client.get("/fr/")
    assert "lang=fr" in r.headers.get("Set-Cookie", "")


def test_unknown_language_is_404(client):
    assert client.get("/de/").status_code == 404


@pytest.mark.parametrize("lang", ["en", "fr"])
@pytest.mark.parametrize("slug", SLUGS)
def test_project_pages(client, lang, slug):
    r = client.get(f"/{lang}/projects/{slug}")
    assert r.status_code == 200
    assert "<h1" in r.get_data(as_text=True)


def test_unknown_project_is_404_and_localized(client):
    r = client.get("/fr/projects/nope")
    assert r.status_code == 404 and "Page introuvable" in r.get_data(as_text=True)


# ---------------------------------------------------------------- content integrity
def test_translation_files_have_same_keys():
    def keys(node, prefix=""):
        if isinstance(node, dict):
            for k, v in node.items():
                yield from keys(v, f"{prefix}{k}.")
        elif isinstance(node, list):
            yield f"{prefix}[{len(node)}]"
            for i, v in enumerate(node):
                yield from keys(v, f"{prefix}{i}.")
        else:
            yield prefix
    en = set(keys(json.loads((ROOT / "translations" / "en.json").read_text(encoding="utf-8"))))
    fr = set(keys(json.loads((ROOT / "translations" / "fr.json").read_text(encoding="utf-8"))))
    assert en == fr, sorted(en ^ fr)


def test_every_project_has_both_languages_and_a_picture():
    for item in json.loads((ROOT / "content" / "projects.json").read_text(encoding="utf-8")):
        assert {"en", "fr"} <= item.keys()
        assert set(item["en"]) == set(item["fr"])
        assert (ROOT / "static" / "img" / "projects" / f"{item['slug']}.svg").is_file()


def test_no_unverified_claims_left_in_pages(client):
    """The ideas that are not real projects must not appear as work."""
    for lang in ("en", "fr"):
        body = client.get(f"/{lang}/").get_data(as_text=True).lower()
        for banned in ("faucet", "robinet", "presence detection", "pi-spi", "your-username", "votre-pseudo", "example.com"):
            assert banned not in body


# ---------------------------------------------------------------- CV downloads
@pytest.mark.parametrize("code,name", [("en", "Abdougafar_Badanaegougnon_CV_EN.pdf"), ("fr", "Abdougafar_Badanaegougnon_CV_FR.pdf")])
def test_cv_download(client, code, name):
    r = client.get(f"/cv/{code}")
    assert r.status_code == 200 and r.mimetype == "application/pdf"
    assert r.data.startswith(b"%PDF")
    assert name in r.headers["Content-Disposition"]


def test_cv_unknown_code(client):
    assert client.get("/cv/de").status_code == 404


def test_home_links_to_both_cvs(client):
    body = client.get("/en/").get_data(as_text=True)
    assert 'href="/cv/en"' in body and 'href="/cv/fr"' in body


# ---------------------------------------------------------------- SEO
def test_seo_tags(client):
    body = client.get("/en/").get_data(as_text=True)
    assert '<link rel="canonical" href="https://example.test/en/">' in body
    assert 'hreflang="fr" href="https://example.test/fr/"' in body
    assert 'property="og:title"' in body and 'property="og:image"' in body
    assert "application/ld+json" in body
    assert body.count("<h1") == 1


def test_sitemap_is_valid_and_complete(client):
    r = client.get("/sitemap.xml")
    root = ElementTree.fromstring(r.data)
    locs = [e.text for e in root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    assert "https://example.test/en/" in locs and "https://example.test/fr/" in locs
    assert len(locs) == 2 * (1 + len(SLUGS))


def test_robots(client):
    assert "Sitemap: https://example.test/sitemap.xml" in client.get("/robots.txt").get_data(as_text=True)


def test_security_headers(client):
    h = client.get("/en/").headers
    assert h["X-Content-Type-Options"] == "nosniff" and "frame-ancestors 'none'" in h["Content-Security-Policy"]


def test_no_inline_script_or_style(client):
    """Required by the Content-Security-Policy (script-src/style-src 'self')."""
    body = client.get("/en/").get_data(as_text=True)
    assert not re.search(r"<script(?![^>]*(src=|application/ld\+json))", body)
    assert " style=" not in body and "<style" not in body
    assert not re.search(r"\son(click|load|error)=", body)


def test_every_local_asset_exists(client):
    body = client.get("/en/").get_data(as_text=True) + client.get(f"/en/projects/{SLUGS[0]}").get_data(as_text=True)
    for path in set(re.findall(r'(?:src|href)="(/static/[^"?]+)', body)):
        assert client.get(path).status_code == 200, path


# ---------------------------------------------------------------- editing photos without touching code
def test_dropping_a_photo_in_static_img_replaces_the_placeholder(app, tmp_path):
    import shutil
    from PIL import Image
    static = tmp_path / "static"
    (static / "img" / "projects").mkdir(parents=True)
    shutil.copy(ROOT / "static" / "img" / "profile-placeholder.svg", static / "img")
    for svg in (ROOT / "static" / "img" / "projects").glob("*.svg"):
        shutil.copy(svg, static / "img" / "projects")
    app.static_folder = str(static)
    client = app.test_client()
    assert "profile-placeholder.svg" in client.get("/en/").get_data(as_text=True)

    Image.new("RGB", (480, 600), "navy").save(static / "img" / "profile.jpg")
    Image.new("RGB", (1280, 720), "teal").save(static / "img" / "projects" / "cve-severity-prediction.png")
    body = client.get("/en/").get_data(as_text=True)
    assert "img/profile.jpg" in body and "profile-placeholder.svg" not in body
    assert "projects/cve-severity-prediction.png" in body and "projects/cve-severity-prediction.svg" not in body
    assert "projects/predictive-maintenance.svg" in body  # untouched projects keep their illustration
