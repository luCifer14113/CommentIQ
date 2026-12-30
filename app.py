import re
import pandas as pd
import requests
import streamlit as st
from transformers import pipeline

TYPES = {
    "Educational": {"Doubts": ["?", "doubt", "confus", "explain", "samajh"],
                    "Requests": ["please", "next video", "notes"]},
    "Gaming": {"Questions": ["?"], "Gameplay talk": ["level", "game", "lag", "bug", "play"]},
    "Story": {"Part 2 requests": ["part 2", "next part", "continue"],
              "Feelings": ["cried", "emotional", "loved", "ending"]},
    "Live": {"Questions": ["?"], "Stream issues": ["lag", "audio", "buffer", "voice"]},
    "Music": {"Favourite parts": ["lyrics", "beat", "voice", "line", "drop"],
              "Replay love": ["repeat", "loop", "again", "addicted"]},
    "TV Show": {"Episode talk": ["episode", "season", "scene"],
                "Characters": ["character", "acting", "actor"]},
    "Trailer": {"Hype": ["waiting", "excited", "blockbuster", "hype"],
                "Release questions": ["release", "when", "date"]},
    "Reality Show": {"Contestants": ["contestant", "winner", "support", "vote"],
                     "Judges and fairness": ["judge", "unfair", "scripted", "eliminat"]},
    "Comedy Concept Show": {"Best moments": ["moment", "part", ":"],
                            "Next episode requests": ["next episode", "guest", "season"]},
    "Comedy": {"Laughs": ["lol", "haha", "funny", "hilarious"],
               "Best lines": ["joke", "punch", "dialogue", ":"]},
    "Animated": {"Characters": ["character", "voice"],
                 "Art and animation": ["animation", "art", "drawing", "graphics"]},
    "Other": {"Questions": ["?"], "Requests": ["please", "next video"]},
}

st.set_page_config(page_title="CommentIQ", page_icon="💬", layout="wide")

@st.cache_resource
def load_model():
    return pipeline("sentiment-analysis",
                    model="cardiffnlp/twitter-xlm-roberta-base-sentiment")

st.title("💬 CommentIQ")

with st.sidebar:
    kind = st.selectbox("1. Video type", list(TYPES))
    link = st.text_input("2. YouTube link")
    key = st.text_input("3. API key", type="password")
    run = st.button("Analyse", type="primary")

if run:
    match = re.search(r"(?:v=|youtu\.be/|shorts/|live/)([\w-]{11})", link)
    if not match or not key:
        st.error("Enter a valid YouTube link and your API key.")
        st.stop()

    data = requests.get(
        "https://www.googleapis.com/youtube/v3/commentThreads",
        params={"part": "snippet", "videoId": match.group(1), "key": key.strip(),
                "maxResults": 100, "textFormat": "plainText"},
        timeout=30,
    ).json()
    if "error" in data:
        st.error(data["error"]["message"])
        st.stop()

    comments = [i["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                for i in data["items"]]
    if not comments:
        st.warning("No comments found.")
        st.stop()

    with st.spinner("Analysing comments..."):
        results = load_model()(comments, truncation=True, max_length=512)

    table = pd.DataFrame({"comment": comments,
                          "sentiment": [r["label"].lower() for r in results]})
    counts = table["sentiment"].value_counts()

    for column, name in zip(st.columns(3), ["positive", "neutral", "negative"]):
        column.metric(name.title(), int(counts.get(name, 0)))
    st.bar_chart(counts)

    for heading, words in TYPES[kind].items():
        found = [c for c in comments if any(w in c.lower() for w in words)]
        st.subheader(f"{heading} ({len(found)})")
        for comment in found[:10]:
            st.text("- " + comment)

    st.download_button("Download report", table.to_csv(index=False).encode("utf-8-sig"),
                       "report.csv", "text/csv")
