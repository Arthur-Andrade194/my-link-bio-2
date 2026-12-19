import logging
import os
from datetime import datetime, timezone

from flask import Flask, abort, flash, jsonify, redirect, render_template, request, url_for
import requests
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev")

NOT_AVAILABLE = "Not Available"

links = [
    {"name": "GitHub", "url": "https://github.com", "title": NOT_AVAILABLE, "description": NOT_AVAILABLE, "image_url": NOT_AVAILABLE},
    {"name": "Wikipedia", "url": "https://www.wikipedia.org", "title": NOT_AVAILABLE, "description": NOT_AVAILABLE, "image_url": NOT_AVAILABLE},
    {"name": "Python", "url": "https://www.python.org", "title": NOT_AVAILABLE, "description": NOT_AVAILABLE, "image_url": NOT_AVAILABLE},
]


def open_graph_tags(url):
    metadata = {
        "title": NOT_AVAILABLE,
        "description": NOT_AVAILABLE,
        "image_url": NOT_AVAILABLE,
    }

    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
    except requests.RequestException as error:
        logger.warning("Failed to fetch Open Graph metadata for URL %s: %s", url, error)
        return metadata

    soup = BeautifulSoup(response.text, "html.parser")
    meta_properties = {
        "title": "og:title",
        "description": "og:description",
        "image_url": "og:image",
    }
    for field, property_name in meta_properties.items():
        tag = soup.find("meta", property=property_name)
        if tag and tag.get("content", "").strip():
            metadata[field] = tag["content"].strip()

    return metadata


@app.route("/")
def home():
    return render_template("index.html", links=links)


@app.route("/health")
def health_check():
    try:
        current_time = datetime.now(timezone.utc).isoformat()
        return jsonify({"status": "ok", "time": current_time}), 200
    except Exception:
        logger.exception("Health check failed")
        return jsonify({"status": "error"}), 500


@app.route("/add", methods=["POST"])
def add_link():
    name = request.form.get("name", "").strip()
    url = request.form.get("url", "").strip()
    if name and url:
        metadata = open_graph_tags(url)
        links.append({"name": name, "url": url, **metadata})
        logger.info("Added link '%s' with URL %s", name, url)
        if all(metadata[field] == NOT_AVAILABLE for field in ("title", "description", "image_url")):
            logger.warning("Could not retrieve Open Graph metadata for URL %s", url)
            flash(
                "We saved your link but could not retrieve a preview for that URL.",
                "warning",
            )
    return redirect(url_for("home"))


@app.route("/delete", methods=["POST"])
def delete_link():
    try:
        link_index = int(request.form.get("link_index", ""))
        if 0 <= link_index < len(links):
            links.pop(link_index)
    except ValueError:
        pass
    return redirect(url_for("home"))


@app.route("/edit/<int:link_index>", methods=["GET", "POST"])
def edit_link(link_index):
    if link_index >= len(links):
        abort(404)

    link = links[link_index]
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        url = request.form.get("url", "").strip()
        if name and url:
            updated_link = {"name": name, "url": url}
            if url != link["url"]:
                updated_link.update(open_graph_tags(url))
            link.update(updated_link)
        return redirect(url_for("home"))

    return render_template("edit.html", link=link, link_index=link_index)


@app.route("/about")
def about():
    return render_template("about.html")


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_server_error(error):
    return render_template("500.html"), 500


if __name__ == "__main__":
    app.run()
