import json, os, re
import requests
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from transformers import pipeline
from rules import rule_label

app = FastAPI(title="CommentIQ API")
TYPES = json.load(open("types.json"))
model = pipeline("sentiment-analysis",
                 model="cardiffnlp/twitter-xlm-roberta-base-sentiment")

@app.get("/api/types")
def types():
    return list(TYPES)

@app.get("/api/analyse")
def analyse(link: str, kind: str):
    match = re.search(r"(?:v=|youtu\.be/|shorts/|live/)([\w-]{11})", link)
    if not match or kind not in TYPES:
        raise HTTPException(400, "Enter a valid YouTube link")
    data = requests.get(
        "https://www.googleapis.com/youtube/v3/commentThreads",
        params={"part": "snippet", "videoId": match.group(1), "maxResults": 100,
                "textFormat": "plainText", "key": os.environ.get("YT_API_KEY")},
        timeout=30).json()
    if "error" in data:
        raise HTTPException(400, data["error"]["message"])
    comments = [i["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                for i in data["items"]]
    results = model(comments, truncation=True, max_length=512) if comments else []
    rows = [{"comment": c, "sentiment": rule_label(c) or r["label"].lower()}
            for c, r in zip(comments, results)]
    groups = {name: [c for c in comments if any(w in c.lower() for w in words)]
              for name, words in TYPES[kind].items()}
    return {"rows": rows, "groups": groups}

@app.get("/api/video")
def video(link: str):
    match = re.search(r"(?:v=|youtu\.be/|shorts/|live/)([\w-]{11})", link)
    if not match:
        raise HTTPException(400, "Bad link")
    data = requests.get("https://www.googleapis.com/youtube/v3/videos",
        params={"part": "snippet,statistics,contentDetails", "id": match.group(1),
                "key": os.environ.get("YT_API_KEY")}, timeout=30).json()
    if not data.get("items"):
        raise HTTPException(404, "Video not found")
    item = data["items"][0]
    info, stats = item["snippet"], item["statistics"]
    length = item["contentDetails"].get("duration", "")[2:].lower()
    return {"title": info["title"], "channel": info["channelTitle"],
            "date": info["publishedAt"][:10], "length": length,
            "thumbnail": info["thumbnails"]["high"]["url"],
            "views": stats.get("viewCount"), "likes": stats.get("likeCount"),
            "comments": stats.get("commentCount")}

app.mount("/", StaticFiles(directory="static", html=True))
