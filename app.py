from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)

links = [
    {"name": "GitHub", "url": "https://github.com"},
    {"name": "Wikipedia", "url": "https://www.wikipedia.org"},
    {"name": "Python", "url": "https://www.python.org"},
]


@app.route("/")
def home():
    return render_template("index.html", links=links)


@app.route("/add", methods=["POST"])
def add_link():
    name = request.form.get("name", "").strip()
    url = request.form.get("url", "").strip()
    if name and url:
        links.append({"name": name, "url": url})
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
            link.update({"name": name, "url": url})
        return redirect(url_for("home"))

    return render_template("edit.html", link=link, link_index=link_index)


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run()
