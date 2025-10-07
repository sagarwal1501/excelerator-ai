import textstat

# -------------------------
# Sub-scorer functions
# -------------------------

def punctuation_and_casing_score(title, description):
    """
    Simple heuristic: penalize ALL CAPS or missing punctuation.
    Returns score between 0 and 1.
    """
    score = 1.0
    text = f"{title} {description}"
    
    if text.isupper():
        score -= 0.5
    if not description.strip().endswith(('.', '!', '?')):
        score -= 0.2
    
    return max(0, min(score, 1))


def length_score(title, description):
    """
    Reward reasonable length of title/description.
    """
    title_len = len(title.split())
    desc_len = len(description.split())
    
    # Title: ideal 5–12 words
    if 5 <= title_len <= 12:
        title_score = 1
    elif title_len < 5:
        title_score = 0.6
    else:
        title_score = 0.7
    
    # Description: ideal 30–120 words
    if 30 <= desc_len <= 120:
        desc_score = 1
    elif desc_len < 30:
        desc_score = 0.5
    else:
        desc_score = 0.7
    
    return (0.4 * title_score + 0.6 * desc_score)


def heuristic_score(title, description):
    """
    Penalize common weak content patterns.
    """
    text = f"{title} {description}".lower()
    score = 1.0
    
    if "free shipping" in text:
        score -= 0.2
    if "best price" in text:
        score -= 0.2
    if len(set(title.split())) < len(title.split()) * 0.6:
        score -= 0.1  # too many repeated words
    
    return max(0, min(score, 1))


def llm_quality_assessment(title, description):
    """
    Placeholder: hook to GPT/LLM for semantic evaluation.
    For now, return neutral score.
    """
    return 0.5


def flesch_reading_ease(description):
    """
    Normalize Flesch score to 0–1, using 40–80 as realistic e-com range.
    """
    raw = textstat.flesch_reading_ease(description)
    normalized = (raw - 40) / (80 - 40)
    return max(0, min(normalized, 1))


# -------------------------
# Aggregator + Calibration
# -------------------------

def calibrate(score, old_min=0.3, old_max=0.5, new_min=0.7, new_max=0.9):
    """
    Re-map raw scores into more intuitive ranges for sellers.
    """
    if score < old_min:
        return new_min * (score / old_min)
    elif score > old_max:
        return new_max + (score - old_max) * (1 - new_max) / (1 - old_max)
    else:
        return new_min + (score - old_min) * (new_max - new_min) / (old_max - old_min)

def quality_label(score: float):
    """
    Map numeric quality score into (emoji, label, color).
    Returns (emoji, label, color).
    """
    if score >= 85:
        return "✅", "Excellent", "green"
    elif score >= 70:
        return "🟢", "Good", "green"
    elif score >= 50:
        return "🟡", "Fair", "orange"
    else:
        return "🔴", "Poor", "red"
    
def evaluate_content_quality(title, description, enable_llm=False):
    """
    Master evaluator for product content.
    Returns final calibrated score + breakdown.
    """
    punct_score = punctuation_and_casing_score(title, description)
    length_score_val = length_score(title, description)
    heuristic = heuristic_score(title, description)
    llm_score = llm_quality_assessment(title, description)
    flesch_score = flesch_reading_ease(description)
    
    # Weighted combination
    raw_score = (
        0.15 * punct_score +
        0.15 * length_score_val +
        0.25 * flesch_score +
        0.25 * heuristic +
        0.20 * llm_score
    )
    raw_score = max(0, min(raw_score, 1))
    
    # Calibrated final score
    final_score = calibrate(raw_score)
    
    return {
        "final_score": round(final_score, 3),
        "breakdown": {
            "punctuation": round(punct_score, 3),
            "length": round(length_score_val, 3),
            "readability": round(flesch_score, 3),
            "heuristics": round(heuristic, 3),
            "llm_eval": round(llm_score, 3)
        }
    }