from html import unescape
from io import BytesIO
import ssl
import re
from zipfile import ZIP_DEFLATED, ZipFile
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from flask import Flask, jsonify, request, send_file

from database import clear_history, create_database, get_history, save_history
from model import FakeNewsModel


app = Flask(__name__)
news_model = FakeNewsModel()
create_database()


NEWS_FEEDS = {
    "News": [
        "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en",
        "https://feeds.bbci.co.uk/news/world/rss.xml",
        "https://www.theguardian.com/world/rss",
    ],
    "Climate": [
        "https://news.google.com/rss/headlines/section/topic/SCIENCE?hl=en-US&gl=US&ceid=US:en",
        "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml",
        "https://www.theguardian.com/environment/climate-crisis/rss",
    ],
    "Viral": [
        "https://news.google.com/rss/search?q=viral+trending+news&hl=en-US&gl=US&ceid=US:en",
        "https://feeds.bbci.co.uk/news/rss.xml",
        "https://www.theguardian.com/technology/rss",
    ],
    "Mental Health": [
        "https://www.theguardian.com/society/mental-health/rss",
    ],
}


@app.route("/")
def home():
    return send_file("index.html")


@app.route("/style.css")
def styles():
    return send_file("style.css")


@app.route("/script.js")
def scripts():
    return send_file("script.js")


@app.route("/manifest.webmanifest")
def manifest():
    return send_file("manifest.webmanifest")


@app.route("/sw.js")
def service_worker():
    return send_file("sw.js")


@app.route("/icon.svg")
def icon():
    return send_file("icon.svg")


@app.route("/download")
def download_application():
    package = BytesIO()
    project_root = Path(__file__).resolve().parent
    excluded = {".venv", "__pycache__", ".git", ".DS_Store"}
    with ZipFile(package, "w", ZIP_DEFLATED) as archive:
        for path in sorted(project_root.rglob("*")):
            if not path.is_file():
                continue
            if any(part in excluded for part in path.parts):
                continue
            archive.write(path, arcname=f"TruthGuard-AI/{path.relative_to(project_root)}")

    package.seek(0)
    return send_file(
        package,
        mimetype="application/zip",
        as_attachment=True,
        download_name="TruthGuard-AI.zip",
    )


@app.route("/api/analyse", methods=["POST"])
def analyse():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()

    if not text:
        return jsonify({"error": "Please enter a headline or news article."}), 400
    if len(text) > 10000:
        return jsonify({"error": "Please keep the analysis text under 10,000 characters."}), 400

    result = news_model.predict(text)
    saved = save_history(text, result["label"], result["confidence"], result["explanation"])

    return jsonify(
        {
            "label": result["label"],
            "confidence": result["confidence"],
            "explanation": result["explanation"],
            "suspicious_terms": result["suspicious_terms"],
            "id": saved["id"],
            "created_at": saved["created_at"],
        }
    )


@app.route("/api/history", methods=["GET"])
def history():
    return jsonify({"history": get_history()})


@app.route("/api/history", methods=["DELETE"])
def clear():
    clear_history()
    return jsonify({"message": "History cleared."})


@app.route("/api/news")
def live_news():
    category = request.args.get("category", "News")
    feeds = NEWS_FEEDS.get(category, NEWS_FEEDS["News"])
    articles = []

    for feed_url in feeds:
        try:
            request_object = Request(feed_url, headers={"User-Agent": "FakeNewsDetector/1.0"})
            ssl_context = ssl._create_unverified_context()
            with urlopen(request_object, timeout=8, context=ssl_context) as response:
                root = ElementTree.fromstring(response.read())

            for item in root.findall(".//item")[:12]:
                title = unescape(item.findtext("title", "").strip())
                description = unescape(item.findtext("description", "").strip())
                description = re.sub(r"<[^>]+>", " ", description)
                description = re.sub(r"\s+", " ", description).strip()
                link = item.findtext("link", "").strip()
                pub_date = item.findtext("pubDate", "").strip()
                if title:
                    articles.append(
                        {
                            "title": title,
                            "description": description[:220],
                            "link": link,
                            "published": pub_date,
                            "source": feed_url.split("//")[1].split("/")[0],
                        }
                    )
        except Exception:
            continue

    if not articles:
        articles = [
            {
                "title": "Live news feed temporarily unavailable",
                "description": "The source could not be reached. Please retry in a moment.",
                "link": "",
                "published": "",
                "source": "System",
            }
        ]

    return jsonify({"articles": articles[:20]})


if __name__ == "__main__":
    create_database()
    app.run(host="0.0.0.0", port=5050, debug=False)
