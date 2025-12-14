from transformers import pipeline

# Load once at app startup (important for performance)
sentiment_model = pipeline(
    "sentiment-analysis",
    model="distilbert/distilbert-base-uncased-finetuned-sst-2-english"
)

def analyze_text(text: str):
    if not text.strip():
        return "UNKNOWN", 0.0, 50.0

    result = sentiment_model(text[:512])[0]
    label = result["label"].upper()
    score = float(result["score"])

    # Map to difficulty percentage
    if "NEG" in label:
        difficulty = 50 + score * 50   # 50..100
    elif "POS" in label:
        difficulty = 50 - score * 50   # 0..50
    else:
        difficulty = 50.0

    return label, score, round(difficulty, 1)
