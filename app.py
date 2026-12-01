import os
from flask import Flask, send_from_directory
from routes.api import api
from utils.config import DATA_DIR

app = Flask(__name__, static_folder="frontend", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024
app.register_blueprint(api, url_prefix="/api")

@app.get("/")
def index():
    return send_from_directory("frontend", "index.html")

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    app.run(host="0.0.0.0", port=5000, debug=True)
