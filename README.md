# 🎵 Vinyl-Manager

Kleine Webanwendung zur Inventarisierung einer Schallplattensammlung: Sammlung (bereits gekaufte
Platten) und Wunschliste, mit optionaler automatischer Metadaten-/Cover-Übernahme über die
Discogs-API.

## Features

- Sammlung & Wunschliste getrennt verwalten
- Wunschlisten-Eintrag mit einem Klick als "gekauft" markieren (verschiebt in die Sammlung)
- Suche/Filter nach Interpret, Titel, Genre, Format
- Detailansicht mit Cover, Tracklist, Zustand, Kaufpreis/-datum, Notizen
- Optional: Discogs-Suche im Formular, füllt Cover, Jahr, Label, Katalognummer, Genre/Stil und
  Tracklist automatisch
- Läuft als einzelner Docker-Container, Daten liegen in einer SQLite-Datei im `data`-Verzeichnis
  (Volume)

## Tech-Stack

- Python / Flask + Flask-SQLAlchemy
- SQLite
- Jinja2-Templates, kein Frontend-Framework
- Gunicorn + Docker für den Betrieb

## Setup mit Docker (empfohlen)

1. `.env` aus der Vorlage anlegen:
   ```
   cp .env.example .env
   ```
2. (Optional, für Discogs-Suche) Personal Access Token erzeugen unter
   https://www.discogs.com/settings/developers und in `.env` als `DISCOGS_TOKEN` eintragen.
   Ohne Token funktioniert die App normal, nur die automatische Suche ist dann ausgeblendet.
3. Container bauen und starten:
   ```
   docker compose up -d --build
   ```
4. Im Browser öffnen: `http://<docker-host>:8080`

Die SQLite-Datenbank liegt in `./data/vinyl.db` auf dem Host und bleibt beim Neustart/Update des
Containers erhalten.

## Deployment über Portainer (Stack aus Git-Repository)

1. Dieses Repository ist bereits auf GitHub – kein lokaler Build nötig.
2. In Portainer: **Stacks → Add stack → Build method: Repository**
3. Repository-URL dieses Projekts eintragen, Branch `main`, Compose-Pfad `docker-compose.yml`.
4. Unter **Environment variables** `DISCOGS_TOKEN` und `SECRET_KEY` setzen (ersetzt die lokale
   `.env`-Datei).
5. **Deploy the stack** – Portainer klont das Repo und baut/startet den Container auf dem
   Docker-Host.
6. Optional: **GitOps updates / Webhook** aktivieren, damit ein `git push` automatisch neu
   deployt.

## Lokale Entwicklung ohne Docker

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python wsgi.py
```

Die App läuft dann unter `http://localhost:5000`.

## Projektstruktur

```
app/
  __init__.py       App-Factory, DB-Initialisierung
  models.py         Datenmodell "Record"
  routes.py         Web- und API-Routen
  discogs.py        Discogs-API-Anbindung
  templates/         Jinja2-Templates
  static/            CSS/JS
data/                SQLite-Datenbank (persistent über Docker-Volume)
Dockerfile
docker-compose.yml
```

## Über dieses Projekt

Entwickelt mit [Claude Code](https://claude.com/claude-code).
