# Portfolio d'Abdougafar BADANAEGOUGNON

Portfolio bilingue (anglais par défaut, français) en **Flask**, positionné « AI/ML Engineer | Python Developer ».
Le contenu est dans des fichiers JSON : tu peux tout modifier sans toucher au code Python.

- Pages : accueil (7 sections) + une page d'étude de cas par projet, en EN et FR (`/en/`, `/fr/`)
- Deux CV PDF (EN et FR), générés par un script, avec boutons de téléchargement
- Mode clair / sombre, responsive, accessible, SEO (sitemap, robots.txt, Open Graph, hreflang)
- Formulaire de contact validé, avec protection anti-spam et limitation de débit
- Prêt pour l'hébergement gratuit : voir **[DEPLOYMENT.md](DEPLOYMENT.md)**

---

## 1. Lancer le site sur ton PC (Windows)

Prérequis : [Python 3.12 ou plus récent](https://www.python.org/downloads/) (coche **Add python.exe to PATH** à l'installation).

Ouvre **PowerShell** dans le dossier du projet :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m  pip install -r requirements.txt
.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
python wsgi.py
```

Ouvre ensuite http://127.0.0.1:5000. Pour arrêter : `Ctrl + C`.

> Si PowerShell refuse d'activer l'environnement : `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, puis recommence.

Lancer les tests (53 tests : pages, langues, CV, formulaire, SEO) :

```powershell
python -m pytest -q
```

---

## 2. Où modifier quoi

| Je veux… | Fichier |
|---|---|
| Changer mon e-mail, mes liens, ma disponibilité (freelance / sur site / temps plein / remote), mes compétences | `content/site.json` |
| Ajouter ou modifier un projet (description, technologies, résultats, liens) | `content/projects.json` |
| Changer un texte du site (bio, titres, expériences, certifications, messages) | `translations/en.json` **et** `translations/fr.json` |
| Changer les couleurs, la mise en page | `static/css/style.css` (couleurs en haut du fichier) |
| Changer le texte des CV | `cv_builder/cv_content.py`, puis régénérer (voir plus bas) |

Règle d'or : **un texte modifié dans `en.json` doit l'être aussi dans `fr.json`** (le test `test_translation_files_have_same_keys` te prévient si tu oublies une clé).

### Ajouter ta photo de profil

Dépose ton image dans `static/img/` sous le nom **`profile.jpg`** (ou `.jpeg`, `.png`, `.webp`).
Format conseillé : portrait 4:5 (par exemple 480 × 600 px), moins de 150 Ko. Rien d'autre à faire : elle remplace l'emplacement gris automatiquement.

### Ajouter une capture d'écran à un projet

Chaque projet a une illustration par défaut (`static/img/projects/<slug>.svg`). Pour la remplacer par une vraie capture, dépose
`static/img/projects/<slug>.png` (ou `.jpg`, `.webp`) au format 16:9 (par exemple 1280 × 720 px). Le `<slug>` est l'identifiant du projet dans `content/projects.json`, par exemple `cve-severity-prediction`.

### Ajouter les liens GitHub et les démos

Dans `content/projects.json`, remplis les champs de chaque projet :

```json
"repo": "https://github.com/gafarcorp/nom-du-depot",
"demo": "https://ton-app.streamlit.app",
```

Tant que `repo` est vide, la page du projet affiche un bouton vers ta page de dépôts GitHub. Un champ `demo` vide n'affiche aucun bouton.

### Ajouter un nouveau projet

1. Copie un bloc existant dans `content/projects.json` et change le `slug` (lettres minuscules et tirets).
2. Remplis les textes `en` **et** `fr`.
3. (Facultatif) ajoute l'image `static/img/projects/<slug>.png`. Sans image, une illustration générique est utilisée.
4. Relance les tests, puis publie.

Le premier projet de la liste est affiché en grand ; les suivants en cartes.

### Mettre à jour les CV

```powershell
# modifie cv_builder/cv_content.py, puis :
python -m cv_builder.build_cv
```

Les deux PDF sont réécrits dans `static/cv/`. Ils font 2 pages, en une seule colonne (compatible ATS), avec du texte sélectionnable.

---

## 3. Configuration (variables d'environnement)

Copie `.env.example` en `.env` pour travailler en local. **Ne publie jamais le fichier `.env`** (il est dans `.gitignore`).
Sur l'hébergeur, tu saisis les mêmes noms dans le tableau de bord.

| Variable | Rôle |
|---|---|
| `APP_ENV` | `production` sur le vrai site (active les cookies sécurisés, HSTS, et exige `SECRET_KEY`) |
| `SECRET_KEY` | Clé secrète (obligatoire en production) : `python -c "import secrets; print(secrets.token_hex(32))"` |
| `SITE_URL` | Adresse publique, par exemple `https://monnom.onrender.com` (sitemap, liens canoniques, aperçu sur les réseaux) |
| `MAIL_PROVIDER` | `resend`, `brevo` ou `smtp` |
| `MAIL_API_KEY`, `MAIL_SENDER` | Pour `resend` / `brevo` |
| `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD` | Pour `smtp` |
| `CONTACT_RECIPIENT` | Adresse qui reçoit les messages (par défaut celle de `site.json`) |

Si l'envoi d'e-mails n'est pas configuré, le formulaire reste visible mais affiche ton adresse e-mail à la place de l'envoi : le site ne plante jamais.

---

## 4. Structure du projet

```
portfolio/
├── wsgi.py              point d'entrée (gunicorn wsgi:app)
├── app.py               création de l'application, en-têtes de sécurité, pages d'erreur
├── config.py            configuration lue dans les variables d'environnement
├── routes.py            URL : pages, contact, CV, sitemap, robots, /healthz
├── content.py           chargement du contenu JSON et traductions
├── forms.py             formulaire de contact (validation)
├── mailer.py            envoi d'e-mail (Resend, Brevo ou SMTP)
├── extensions.py        limitation de débit
├── content/             site.json, projects.json
├── translations/        en.json, fr.json
├── templates/           pages Jinja2 (partials/ = sections)
├── static/              css/, js/, img/, cv/ (PDF), vendor/ (Bootstrap)
├── cv_builder/          génération des CV en PDF (ReportLab)
├── scripts/             génération des illustrations
├── tests/               53 tests automatiques
├── Procfile, gunicorn.conf.py, render.yaml, requirements*.txt, .python-version
└── DEPLOYMENT.md        guide d'hébergement gratuit pas à pas
```

## 5. Choix techniques

- **Bootstrap 5.3 et Bootstrap Icons sont inclus dans `static/vendor/`** : aucune dépendance à un CDN, donc pas de requête vers des sites tiers, et une politique de sécurité (CSP) stricte (`script-src 'self'`).
- **Anti-spam du formulaire** : jeton CSRF, champ piège invisible (honeypot), délai minimal entre l'affichage et l'envoi, et limite de 5 messages par heure et par adresse IP.
- **Traductions** : aucune chaîne en dur dans les modèles ; tout vient de `translations/*.json`. Une clé manquante retombe sur l'anglais au lieu de planter.
- **Une seule couleur d'accent** (turquoise) et des animations discrètes, désactivées si le visiteur préfère moins d'animations.
- **Limite connue** : la limitation de débit est stockée en mémoire. Avec un seul processus (réglage par défaut), elle est exacte ; si tu passes à plusieurs processus, chacun compte séparément.
