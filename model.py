def analyze_performance(score, total):

    accuracy = score / total

    if accuracy < 0.4:
        level = "Weak"
        suggestion = "Focus on basics and revise concepts."

    elif accuracy < 0.7:
        level = "Average"
        suggestion = "Practice more questions."

    else:
        level = "Strong"
        suggestion = "Great work! Try advanced questions."

    return level, suggestion, accuracy