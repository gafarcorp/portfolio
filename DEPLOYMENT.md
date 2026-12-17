# Héberger le portfolio gratuitement

Ce guide compare les hébergeurs gratuits compatibles Flask, recommande un choix, puis détaille chaque étape sous **Windows**.

> Les offres gratuites changent souvent. Les informations ci-dessous viennent des pages officielles consultées le 16 décembre 2026 ; revérifie les limites sur le site de l'hébergeur avant de t'engager.

---

## 1. Comparatif

| | **Render** (offre gratuite) | **PythonAnywhere** (compte gratuit) | **Koyeb** (offre gratuite) |
|---|---|---|---|
| Flask pris en charge | Oui (gunicorn) | Oui (fichier WSGI) | Oui (gunicorn, via GitHub ou Docker) |
| Mise en veille | **Oui, après 15 min sans visite** ; le premier visiteur attend environ une minute | **Non** | Oui (mise en veille après un temps sans trafic, à vérifier dans leur offre actuelle) |
| Limites principales | 750 h gratuites par mois ; sans disque persistant (ici sans importance) | 1 application, 512 Mio de disque, **l'application expire au bout de 1 mois : il faut cliquer sur « Extend » dans l'onglet Web** | Une petite instance (512 Mo de RAM) ; conditions à vérifier |
| Domaine personnalisé | Oui, HTTPS automatique | **Non en gratuit** (réservé aux comptes payants) : adresse `ton-nom.pythonanywhere.com` | Oui (à vérifier) |
| Déploiement | Moyen : GitHub, puis déploiement automatique à chaque `git push` | Moyen à difficile : console, environnement virtuel, fichier WSGI, onglet Web | Moyen : GitHub ou Docker |
| Intégration GitHub | **Oui, déploiement automatique** | Non (tu fais `git pull` dans une console, puis « Reload ») | Oui |
| **E-mails du formulaire** | **SMTP bloqué en gratuit** (ports 25, 465, 587) : il faut une API d'e-mail en HTTP | SMTP limité à Gmail ; les API d'e-mail en HTTP fonctionnent | À vérifier |
| Convient à un portfolio pro ? | Oui, avec la veille en tête (voir astuce) | Oui pour la fiabilité, mais sans domaine propre et avec une prolongation mensuelle | Oui, avec les mêmes réserves |

Autres pistes : GitHub Pages, Netlify ou Cloudflare Pages n'exécutent pas Python, donc ne conviennent à ce projet que sous forme de site statique exporté (non fourni).

## 2. Recommandation

**Render** : c'est le plus simple à maintenir. Tu publies une mise à jour avec un simple `git push`, tu peux brancher ton propre nom de domaine plus tard, et le HTTPS est automatique.

Son défaut est la mise en veille. Deux solutions :

1. **Un service de ping gratuit** (par exemple UptimeRobot ou cron-job.org) qui appelle `https://TON-SITE/healthz` toutes les 10 minutes. Render indique qu'un service qui reçoit du trafic au moins toutes les 15 minutes ne s'endort pas. Un seul service gratuit consomme environ 720 des 750 heures mensuelles, donc cela passe.
2. Sinon, accepte le réveil de la première visite, ce qui est moins bon pour un recruteur pressé.

**PythonAnywhere** est le meilleur plan B si tu veux un site toujours réveillé sans astuce, à condition d'accepter l'adresse `.pythonanywhere.com` et de prolonger l'application chaque mois (un oubli la fait expirer).

Dans les deux cas, ni l'un ni l'autre n'offre la fiabilité d'un hébergement payant. Garde ton profil LinkedIn et tes CV PDF à jour pour ne pas dépendre d'un seul lien.

---

## 3. Préparer le projet (une seule fois)

### 3.1 Installer les outils

- **Python 3.12+** : https://www.python.org/downloads/ (coche *Add python.exe to PATH*)
- **Git pour Windows** : https://git-scm.com/download/win (options par défaut)
- Un compte **GitHub** : https://github.com

### 3.2 Tester en local

Suis la section 1 du [README](README.md) : `python -m pytest -q` doit afficher `53 passed`, et le site doit s'ouvrir sur http://127.0.0.1:5000.

### 3.3 Personnaliser avant de publier

- Ajoute ta photo : `static/img/profile.jpg`
- Ajoute les liens `repo` (et `demo` s'il y en a) de tes projets dans `content/projects.json`
- Relis tes textes dans `translations/en.json` et `translations/fr.json`

### 3.4 Mettre le code sur GitHub

Dans PowerShell, dans le dossier du projet :

```powershell
git init
git add .
git commit -m "Portfolio initial"
git branch -M main
```

Sur github.com : **New repository** (nom : `portfolio`, **Public** ou Private, ne coche aucune case d'initialisation). Copie l'adresse du dépôt, puis :

```powershell
git remote add origin https://github.com/gafarcorp/portfolio.git
git push -u origin main
```

Vérifie que `.env` n'apparaît **pas** sur GitHub (il est ignoré par `.gitignore`).

---

## 4. Créer l'envoi d'e-mails du formulaire (Resend, gratuit)

Sur Render gratuit, SMTP est bloqué : on utilise donc l'API HTTP de **Resend**.

1. Crée un compte sur https://resend.com.
2. Menu **API Keys** → *Create API Key* → copie la clé (elle commence par `re_`).
3. Sans domaine à toi, garde l'expéditeur par défaut `Portfolio <onboarding@resend.dev>`. Resend n'autorise alors l'envoi qu'**vers l'adresse e-mail de ton compte Resend** : crée donc ton compte avec `gafarbadana@outlook.com` (l'adresse qui doit recevoir les messages).
4. Plus tard, si tu achètes un domaine, tu pourras le vérifier dans Resend et changer `MAIL_SENDER`.

> Je n'ai pas pu tester l'envoi réel (pas de clé, ni d'accès réseau ici). Le code est testé avec des appels simulés. Après ton déploiement, **envoie-toi un message de test** depuis le formulaire. Si cela échoue, les journaux de Render affichent la réponse de Resend (clé invalide, expéditeur refusé, etc.).

Alternative : **Brevo** (`MAIL_PROVIDER=brevo`) avec un expéditeur validé dans leur interface.

---

## 5. Déployer sur Render (recommandé)

### Option A : par Blueprint (le plus rapide)

1. Crée un compte sur https://render.com (connexion avec GitHub).
2. **New** → **Blueprint** → choisis ton dépôt `portfolio`. Render lit `render.yaml`.
3. Renseigne les variables demandées :
   - `SITE_URL` : l'adresse que Render va te donner, du type `https://portfolio-xxxx.onrender.com`. Si tu ne la connais pas encore, mets une valeur provisoire, puis corrige-la après le premier déploiement.
   - `MAIL_API_KEY` : ta clé Resend.
4. Clique sur **Apply**. Le premier déploiement dure quelques minutes.

### Option B : à la main

**New** → **Web Service** → ton dépôt, puis :

| Champ | Valeur |
|---|---|
| Runtime | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn wsgi:app -c gunicorn.conf.py` |
| Instance Type | Free |
| Health Check Path | `/healthz` |

Dans **Environment**, ajoute :

```
APP_ENV=production
SECRET_KEY=<une valeur aléatoire de 64 caractères>
SITE_URL=https://portfolio-xxxx.onrender.com
MAIL_PROVIDER=resend
MAIL_API_KEY=re_xxxxxxxx
MAIL_SENDER=Portfolio <onboarding@resend.dev>
CONTACT_RECIPIENT=gafarbadana@outlook.com
PYTHON_VERSION=3.12.8
```

Pour générer `SECRET_KEY` : `python -c "import secrets; print(secrets.token_hex(32))"`.

### Après le déploiement

1. Ouvre l'adresse fournie (`https://….onrender.com`) : le site doit s'afficher en anglais.
2. Vérifie `/fr/`, un projet, les deux CV (`/cv/en`, `/cv/fr`) et envoie un message de test.
3. Contrôle `/sitemap.xml` : les adresses doivent commencer par ton vrai `SITE_URL`.
4. Crée un ping gratuit sur UptimeRobot (ou cron-job.org) vers `https://TON-SITE/healthz`, toutes les 10 minutes.
5. Dans la **Google Search Console**, ajoute ton site et envoie `https://TON-SITE/sitemap.xml` pour accélérer l'indexation.

Si le build échoue à cause de la version de Python, ouvre les journaux : ils disent quelle version est acceptée. Modifie alors `PYTHON_VERSION` (et `.python-version`).

### Mettre à jour le site plus tard

```powershell
git add .
git commit -m "Ajout du projet X"
git push
```

Render redéploie automatiquement.

### Brancher un nom de domaine (facultatif)

Un domaine coûte quelques euros par an (le gratuit n'existe pas de façon fiable).

1. Render → ton service → **Settings** → **Custom Domains** → *Add Custom Domain*.
2. Render affiche les enregistrements DNS à créer (un `CNAME` pour `www`, et un enregistrement pour le domaine nu). Crée-les chez ton registrar, **avec exactement les valeurs affichées par Render**.
3. Attends la vérification (de quelques minutes à quelques heures) : le HTTPS est ensuite activé automatiquement.
4. Mets à jour la variable `SITE_URL` avec ton domaine, pour que le sitemap et les liens canoniques soient corrects.

---

## 6. Plan B : PythonAnywhere

1. Crée un compte gratuit sur https://www.pythonanywhere.com. Ton site sera `https://TON-NOM.pythonanywhere.com`.
2. Onglet **Consoles** → *Bash*, puis :

   ```bash
   git clone https://github.com/gafarcorp/portfolio.git
   cd portfolio
   python3.12 -m venv ~/.venvs/portfolio
   source ~/.venvs/portfolio/bin/activate
   pip install -r requirements.txt
   ```

   (si `python3.12` n'existe pas, choisis une version disponible, 3.10 ou plus récente.)
3. Onglet **Web** → *Add a new web app* → **Manual configuration** → choisis la même version de Python.
4. Dans **Virtualenv**, saisis `/home/TON-NOM/.venvs/portfolio`.
5. Dans **Code**, mets `/home/TON-NOM/portfolio` comme *Source code* et *Working directory*.
6. Clique sur le lien **WSGI configuration file**, supprime son contenu et colle :

   ```python
   import os
   import sys

   project = "/home/TON-NOM/portfolio"
   if project not in sys.path:
       sys.path.insert(0, project)

   os.environ["APP_ENV"] = "production"
   os.environ["SECRET_KEY"] = "COLLE-ICI-UNE-VALEUR-ALEATOIRE-DE-64-CARACTERES"
   os.environ["SITE_URL"] = "https://TON-NOM.pythonanywhere.com"
   os.environ["MAIL_PROVIDER"] = "resend"
   os.environ["MAIL_API_KEY"] = "re_xxxxxxxx"
   os.environ["MAIL_SENDER"] = "Portfolio <onboarding@resend.dev>"
   os.environ["CONTACT_RECIPIENT"] = "gafarbadana@outlook.com"

   from wsgi import app as application
   ```

   Ce fichier reste sur PythonAnywhere, il n'est pas dans ton dépôt GitHub.
7. Dans **Static files**, ajoute : URL `/static/` → dossier `/home/TON-NOM/portfolio/static`.
8. Clique sur **Reload**, puis ouvre ton adresse.
9. **Chaque mois**, reviens dans l'onglet Web et clique sur le bouton d'extension (*Extend*) pour que l'application n'expire pas.

Mettre à jour : dans une console Bash, `cd portfolio && git pull`, puis **Reload** dans l'onglet Web. Les e-mails passent par l'API Resend (la liste des sites autorisés de PythonAnywhere accepte les API d'e-mail en HTTP, d'après leur documentation).

---

## 7. En cas de problème

| Symptôme | Cause probable et remède |
|---|---|
| `RuntimeError: SECRET_KEY is not set` | Ajoute la variable `SECRET_KEY` sur l'hébergeur. |
| Le site se charge sans mise en forme | Sur PythonAnywhere, vérifie le chemin *Static files* (`/static/`). |
| Le sitemap affiche `127.0.0.1` | La variable `SITE_URL` manque ou est fausse. |
| Le formulaire répond « temporairement indisponible » | Les variables d'e-mail ne sont pas toutes renseignées. Le site affiche ton adresse à la place. |
| Le formulaire répond « n'a pas pu être envoyé » | Regarde les journaux : l'API d'e-mail y explique le refus (clé, expéditeur). |
| Erreur 429 | Plus de 5 messages par heure depuis la même adresse IP (protection anti-spam). |
| Premier chargement très lent sur Render | La mise en veille : mets en place le ping de la section 5. |
