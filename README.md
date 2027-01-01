# CommentIQ
Understand what viewers are saying in YouTube comments.

## Features
- 13 video types with keyword highlights
- Positive, neutral, negative and question detection (ML model + rules)
- Video details, top words, popular moments, search and CSV download
- Animated interface with dark mode

## Run it (Windows PowerShell)
    pip install -r requirements.txt
    $env:YT_API_KEY = "your YouTube Data API key"
    py -m uvicorn api:app

Open http://127.0.0.1:8000

## Limitations
Reads up to 100 top-level comments. An earlier version scored 70% on 100
hand-labelled comments from one video, so expect mistakes.
