import re
import requests
import streamlit as st
from transformers import pipeline

TYPES = {
    "Educational": {"Doubts": ["?", "doubt", "confus", "explain", "understand"],
                    "Requests": ["please", "next video", "notes"]},
    "Gaming": {"Questions": ["?"],
               "Gameplay talk": ["level", "game", "lag", "bug", "play"]},
    "Story": {"Part 2 requests": ["part 2", "next part", "continue"],
              "Feelings": ["cried", "emotional", "loved", "ending"]},
    "Other": {"Questions": ["?"], "Requests": ["please", "next video"]},
}

@st.cache_resource
def load_model():
    return pipeline("sentiment-analysis",
                    model="cardiffnlp/twitter-xlm-roberta-base-sentiment")

st.title("CommentIQ")
kind = st.selectbox("1. Select the video type", list(TYPES))
link = st.text_input("2. Paste the YouTube link")
key = st.text_input("3. Your API key", type="password")

if st.button("Analyse"):
    match = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", link)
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

    labels = [r["label"].lower() for r in results]
    for column, name in zip(st.columns(3), ["positive", "neutral", "negative"]):
        column.metric(name.title(), labels.count(name))

    for heading, words in TYPES[kind].items():
        found = [c for c in comments if any(w in c.lower() for w in words)]
        st.subheader(f"{heading} ({len(found)})")
        for comment in found[:10]:
            st.text("- " + comment)
