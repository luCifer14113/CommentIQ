# CommentIQ
Analyses YouTube comments for different types of videos.

## Features
- Choose a video type: Educational, Gaming, Story or Other
- Positive, neutral and negative comment counts (ML model)
- Keyword-based lists of doubts, questions and requests

## Built with
Python, Streamlit, Hugging Face Transformers, YouTube Data API

## Run it
    pip install -r requirements.txt
    streamlit run app.py
You need your own YouTube Data API key.

## Limitations
Analyses up to 100 comments. Keyword matching can be wrong.
