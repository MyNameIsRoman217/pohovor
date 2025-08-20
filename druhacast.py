
import os
from typing import Dict, List, Optional
import requests
from flask import Flask, jsonify, request, send_from_directory
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")
CSE_ID = os.getenv("GOOGLE_CSE_ID")

GOOGLE_CSE_URL = "https://www.googleapis.com/customsearch/v1"
DEFAULT_LANG = "sk"
MAX_RESULTS = 10  

app = Flask(__name__, static_folder=None)


def clamp_count(raw: int) -> int:
    try:
        n = int(raw)
    except (TypeError, ValueError):
        n = MAX_RESULTS
    return max(1, min(n, MAX_RESULTS))

def build_google_params(query: str, limit: int, lang: str) -> Dict[str, str]:
    return {
        "key": API_KEY,
        "cx": CSE_ID,
        "q": query,
        "num": limit,      
        "start": 1,        
        "hl": lang or DEFAULT_LANG,
        "safe": "off",
    }


def normalize_item(item: dict) -> Optional[Dict[str, str]]:
    title = (item.get("title") or "").strip()
    link = (item.get("link") or "").strip()
    snip = (item.get("snippet") or "").strip()
    if not title or not link:
        return None
    return {"title": title, "link": link, "snippet": snip}


def fetch_google_items(params: Dict[str, str]) -> List[dict]:
    if not API_KEY or not CSE_ID:
        raise RuntimeError("No GOOGLE_API_KEY or GOOGLE_CSE_ID")

    r = requests.get(GOOGLE_CSE_URL, params=params, timeout=20)
    r.raise_for_status()
    return r.json().get("items", []) or []


def cse_search(query: str, limit: int = MAX_RESULTS, lang: str = DEFAULT_LANG) -> List[Dict[str, str]]:
    limit = clamp_count(limit)
    params = build_google_params(query, limit, lang)
    raw_items = fetch_google_items(params)

    out: List[Dict[str, str]] = []
    for it in raw_items:
        clean = normalize_item(it)
        if clean:
            out.append(clean)
        if len(out) >= limit:
            break
    return out

@app.get("/")
def home():
    return send_from_directory(".", "index.html")

@app.get("/druhacast.js")
def serve_js():
    return send_from_directory(".", "druhacast.js")

@app.get("/druhacast.css")
def serve_css():
    return send_from_directory(".", "druhacast.css")

@app.get("/search")
def search():
    q = (request.args.get("q") or "").strip()
    if not q:
        return jsonify({"error": "missing q"}), 400

    limit = clamp_count(request.args.get("count", MAX_RESULTS))
    lang  = (request.args.get("lang") or request.args.get("hl") or DEFAULT_LANG).strip() or DEFAULT_LANG

    try:
        results = cse_search(q, limit, lang)
        return jsonify({"results": results})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
