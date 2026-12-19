# My Links

## Project Overview

A Flask link-in-bio page for collecting and sharing website links.

## Features

- Add links by entering a site name and URL on the homepage.
- Fetch each site’s Open Graph title, description, and image URL for a rich card. Missing metadata or fetch errors display as “Not Available.”
- Show a warning after saving a link when none of its preview metadata could be retrieved, and mark cards with missing metadata as “Preview incomplete.”
- Check service health with `GET /health`, which returns a JSON status and the current UTC time.
- Edit or delete links from their cards.
- View an About page and custom 404 and 500 error pages.
- Link data is stored in memory and resets when the app restarts.

## Setup

Create and activate a virtual environment, then install the project dependencies and start the app:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open the local address printed by Flask. To run the app with Gunicorn, use:

```bash
gunicorn app:app
```

Flask uses `SECRET_KEY` to secure session-backed flash messages. Locally, the app defaults to `dev`; set `SECRET_KEY` to a private value for other deployments. The Render Blueprint in `render.yaml` generates this value for the hosted service.

## Dependencies

Install the pinned dependencies listed in `requirements.txt`:

- Flask 3.1.3 — web application and routing.
- Gunicorn 27.0.1 — production WSGI server.
- Requests 2.34.2 — fetch page HTML for link metadata.
- Beautiful Soup 4.15.0 — parse Open Graph metadata from page HTML.
