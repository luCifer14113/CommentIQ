import re

QUESTION_WORDS = ["how", "when", "why", "what", "which", "where",
                  "kaise", "kaha", "kya", "kyu", "kyun", "kab"]
QUESTION_STRONG = ["doubt", "samajh nahi", "samajh mein nahi",
                   "please explain", "explain karo", "how to", "how do",
                   "why is", "why does", "what is", "what are",
                   "where is", "when will", "which is", "kya hai"]

NEGATIVE = ["bad", "worst", "boring", "waste", "not good", "not clear",
            "bakwas", "bekar", "useless", "confusing", "audio is bad",
            "voice is bad", "too fast", "not helpful"]

POSITIVE = ["thank", "thanks", "great", "best", "amazing", "awesome", "good",
            "love", "helpful", "mast", "badhiya", "shukriya", "nice",
            "excellent", "super", "completed", "lecture", "teacher",
            "professor", "university", "consistency", "vid till", "keep it up",
            "perfect", "clear", "smooth"]

EXPLANATION_MARKERS = ["here is", "step-by-step", "solution", "issue",
                       "problem", "fix", "python", "column", "index",
                       "before:", "after:", "breakdown", "just tried",
                       "error message", "code", "sklearn", "transform"]

POSITIVE_IDIOMS = ["not bad", "not boring", "no doubt", "not waste"]

def _count(text, words):
    return sum(1 for w in words if re.search(r"\b" + re.escape(w) + r"\b", text))

def rule_label(comment):
    text = re.sub(r"http\S+|www\.\S+", "", comment.lower()).strip()
    if not text:
        return None

    # Emojis / laughs -> positive
    if re.search(r"(😂|😊|😍|❤️|🔥|🙏|haha|hehe|lol)", text):
        return "positive"

    # Positive idioms first
    if any(re.search(r"\b" + re.escape(p) + r"\b", text) for p in POSITIVE_IDIOMS):
        return "positive"

    # Detect long tutorial explanations / solutions
    is_explanation = (len(text) > 120) or _count(text, EXPLANATION_MARKERS) >= 2

    # Strong doubt phrases, unless it's a long explanation
    if not is_explanation and _count(text, ["doubt", "samajh nahi",
                                            "samajh mein nahi",
                                            "please explain",
                                            "explain karo"]) > 0:
        return "question"

    pos_score = _count(text, POSITIVE)
    neg_score = _count(text, NEGATIVE)

    # Explanations shouldn't be marked negative just because they mention "issue/error/fix"
    if is_explanation:
        if pos_score > 0 and neg_score == 0:
            return "positive"
        # let ML decide between neutral / positive
        return None

    # Question rule: short doubts ending with '?' or starting with question word
    ends_q = text.rstrip().endswith("?")
    starts_q = bool(re.match(r"^(how|when|why|what|which|where|can you|kya|kaise|kyu|kyun|kab)\b", text))

    if ends_q or starts_q or _count(text, QUESTION_STRONG) > 0:
        # "how amazing/good/great" is praise, not a question
        if pos_score > 0 and neg_score == 0 and re.search(
                r"\bhow\s+(amazing|good|great|nice|beautiful)\b", text):
            return "positive"
        return "question"

    # Short question with a question word (no '?')
    if len(text) < 100 and _count(text, QUESTION_WORDS) > 0 and pos_score <= neg_score:
        return "question"

    # Sentiment scores
    if neg_score > pos_score:
        return "negative"
    if pos_score > neg_score:
        return "positive"

    return None
