def calculate_percentages(answers):
    percentages = {}
    for category, values in answers.items():
        max_score = len(values) * 4
        score = sum(values)
        percentages[category] = round((score / max_score) * 100, 1)
    return percentages


def concern_level(pct):
    if pct < 30:
        return "Low concern"
    elif pct < 60:
        return "Moderate concern"
    else:
        return "High concern"
