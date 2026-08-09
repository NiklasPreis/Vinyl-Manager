<div align="center">

# 🎵 Vinyl-Manager

**Deine Schallplattensammlung digital verwaltet — Sammlung, Wunschliste & Discogs-Import in einer kleinen, selbst gehosteten Web-App.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-persistente%20Daten-07405E?logo=sqlite&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)
![Built with Claude Code](https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white)

</div>

---

## Inhalt

- [Features](#-features)
- [Tech-Stack](#-tech-stack)
- [Setup mit Docker](#-setup-mit-docker-empfohlen)
- [Deployment über Portainer](#-deployment-über-portainer-stack-aus-git-repository)
- [Lokale Entwicklung](#-lokale-entwicklung-ohne-docker)
- [Projektstruktur](#-projektstruktur)
- [Über dieses Projekt](#-über-dieses-projekt)

## ✨ Features

| | |
|---|---|
| 📀 **Sammlung & Wunschliste** | getrennt verwalten, jederzeit ein Klick zum Umbuchen |
| 🛒 **"Als gekauft markieren"** | verschiebt Wunschlisten-Einträge direkt in die Sammlung |
| 🔍 **Suche & Filter** | nach Interpret, Titel, Genre und Format |
| 🖼️ **Detailansicht** | Cover, Tracklist, Zustand, Kaufpreis/-datum, Notizen |
| 🌐 **Discogs-Import** | Cover, Jahr, Label, Katalognummer, Genre/Stil & Tracklist automatisch übernehmen |
| 🐳 **Ein Container** | Daten liegen persistent als SQLite-Datei im `data`-Volume |

## 🧱 Tech-Stack

- **Backend:** Python · Flask · Flask-SQLAlchemy
- **Datenbank:** SQLite
- **Frontend:** Jinja2-Templates, schlichtes CSS/JS — kein Build-Step, kein Framework
- **Betrieb:** Gunicorn hinter Docker

## 🚀 Setup mit Docker (empfohlen)

1. `.env` aus der Vorlage anlegen:
   ```bash
   cp .env.example .env
   ```
2. *(Optional, für Discogs-Suche)* Personal Access Token erzeugen unter
   [discogs.com/settings/developers](https://www.discogs.com/settings/developers) und in `.env`
   als `DISCOGS_TOKEN` eintragen. Ohne Token läuft die App normal, nur die automatische Suche
   bleibt ausgeblendet.
3. Container bauen und starten:
   ```bash
   docker compose up -d --build
   ```
4. Im Browser öffnen: **http://\<docker-host\>:8080**

> Die SQLite-Datenbank liegt in `./data/vinyl.db` auf dem Host und bleibt bei Neustart/Update des
> Containers erhalten.

## 🐳 Deployment über Portainer (Stack aus Git-Repository)

1. **Stacks → Add stack**, Build method **Repository**
2. Repository-URL dieses Projekts eintragen, Branch `main`, Compose-Pfad `docker-compose.yml`
3. Unter **Environment variables** `DISCOGS_TOKEN` und `SECRET_KEY` setzen (ersetzt die lokale
   `.env`-Datei)
4. **Deploy the stack** — Portainer klont das Repo und baut/startet den Container auf dem
   Docker-Host
5. Optional: **GitOps updates / Webhook** aktivieren, damit ein `git push` automatisch neu
   deployt

## 💻 Lokale Entwicklung ohne Docker

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python wsgi.py
```

Die App läuft dann unter **http://localhost:5000**.

## 📁 Projektstruktur

```
app/
├── __init__.py       # App-Factory, DB-Initialisierung
├── models.py         # Datenmodell "Record"
├── routes.py         # Web- und API-Routen
├── discogs.py         # Discogs-API-Anbindung
├── templates/         # Jinja2-Templates
└── static/            # CSS/JS
data/                   # SQLite-Datenbank (persistent über Docker-Volume)
Dockerfile
docker-compose.yml
```

## 🙏 Über dieses Projekt

Entwickelt mit [Claude Code](https://claude.com/claude-code).
