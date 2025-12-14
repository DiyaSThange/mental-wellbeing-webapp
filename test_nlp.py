from models.sentiment import analyze_text

text = "I feel emotionally drained and sad"
label, score = analyze_text(text)

print(label, score)
