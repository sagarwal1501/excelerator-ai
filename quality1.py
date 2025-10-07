# utils/quality.py
import math
import re
import os
import openai

openai.api_key = os.getenv("OPENAI_API_KEY", None)

# ---------- Local heuristic helpers ----------

def _tokenize_words(text):
    return re.findall(r"\w+", text.lower())

def flesch_reading_ease(text):
    """
    Compute the Flesch Reading Ease score.
    Higher is easier to read. Typical scale 0-100.
    """
    # basic sentence split
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    words = _tokenize_words(text)
    num_sentences = max(len(sentences), 1)
    num_words = max(len(words), 1)

    # estimate syllables using vowels groups heuristic (fast but approximate)
    def syllable_count(word):
        word = word.lower()
        word = re.sub(r'[^a-z]', '', word)
        if len(word) == 0:
            return 0
        groups = re.findall(r'[aeiouy]+', word)
        syllables = max(1, len(groups))
        # small adjustments
        if word.endswith('e'):
            syllables = max(1, syllables - 1)
        return syllables

    syllables = sum(syllable_count(w) for w in words)
    # Flesch reading ease formula
    # RE = 206.835 - 1.015*(words/sentences) - 84.6*(syllables/words)
    score = 206.835 - 1.015 * (num_words / num_sentences) - 84.6 * (syllables / num_words)
    # clamp
    return max(0.0, min(100.0, score))

def keyword_presence_score(text, keywords):
    """
    Score how well the text includes provided keywords.
    Returns 0-100.
    """
    if not keywords:
        return 50.0
    text_l = text.lower()
    total = len(keywords)
    present = 0
    for k in keywords:
        k = k.strip().lower()
        if not k:
            continue
        # check for exact match or phrase presence
        if re.search(r'\b' + re.escape(k) + r'\b', text_l):
            present += 1
        else:
            # fuzzy: words present
            words = k.split()
            if all(w in text_l for w in words):
                present += 1
    return (present / total) * 100.0

def length_score(text, ideal_min=50, ideal_max=300):
    """
    Score based on length being within an 'ideal' window for descriptions.
    Returns 0-100, best at center of interval.
    """
    n = len(text.split())
    if n == 0:
        return 0.0
    # if within range -> full score, else decay linearly
    if ideal_min <= n <= ideal_max:
        return 100.0
    # distance from nearest bound
    dist = min(abs(n - ideal_min), abs(n - ideal_max))
    # choose a decay scale
    score = max(0.0, 100.0 - (dist / max(1, ideal_min)) * 100.0)
    return score

def punctuation_and_casing_score(text):
    """
    Simple heuristic: penalize excessive uppercase words, too many exclamation marks,
    and reward proper sentence casing.
    """
    words = text.split()
    if not words:
        return 50.0
    all_caps = sum(1 for w in words if w.isupper() and len(w) > 1)
    exclaims = text.count('!')
    penalties = all_caps * 2 + max(0, exclaims - 2) * 2
    # base 100 - scaled penalties
    score = max(0.0, 100.0 - penalties)
    # check sentence-case ratio: proportion of sentences starting with uppercase
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    if sentences:
        good_start = sum(1 for s in sentences if s and s[0].isupper())
        ratio = good_start / len(sentences)
        score = (score * 0.6) + (ratio * 40)  # weight casing lightly
    return score

# ---------- Aggregate heuristic scorer ----------

def heuristic_score(text, keywords=None):
    """
    Combine the heuristics into a 0-100 score.
    Weights are tunable.
    """
    fr = flesch_reading_ease(text)          # 0-100
    kw = keyword_presence_score(text, keywords or [])
    ln = length_score(text)
    pc = punctuation_and_casing_score(text)

    # weights (tune as needed)
    w_fr, w_kw, w_ln, w_pc = 0.30, 0.35, 0.20, 0.15
    combined = fr * w_fr + kw * w_kw + ln * w_ln + pc * w_pc
    return round(combined, 1), {
        "flesch_reading_ease": round(fr, 1),
        "keyword_presence": round(kw, 1),
        "length_score": round(ln, 1),
        "punctuation_casing": round(pc, 1)
    }

# ---------- Optional: LLM-based critique ----------

def llm_quality_assessment(text, product_title=None, features=None, keywords=None):
    """
    Ask a small LLM to score the text on multiple axes and give short feedback.
    Returns a dict: {score: 0-100, breakdown: {...}, feedback: "..." }
    This call costs tokens; keep concise.
    """
    if openai.api_key is None:
        return None

    prompt = f"""
You are a seasoned ecommerce copy expert and product marketer. 
Given the product title and bullets, evaluate the following piece of copy and return a JSON object with:
- overall_score (0-100): an overall quality rating for ecommerce conversions
- clarity (0-100)
- persuasiveness (0-100)
- SEO_fit (0-100)
- tone_match (0-100)  # how well it matches the requested tone
- feedback: 2-3 short bullets on how to improve it (strings)

Respond ONLY with valid JSON.

ProductTitle: {product_title}
Features: {features}
Keywords: {keywords}
Copy: {text}
"""
    try:
        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert ecommerce copywriter and conversion optimizer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0,
            max_tokens=200
        )
        content = resp['choices'][0]['message']['content'].strip()
        # content should be JSON; try to parse safely
        import json
        parsed = json.loads(content)
        return parsed
    except Exception as e:
        # graceful fallback
        return {"error": f"LLM assessment failed: {e}"}

# ---------- Public API: combine heuristic + optional LLM ----------

def score_copy(text, keywords=None, product_title=None, features=None, enable_llm=True):
    """
    Returns combined_score (0-100), and details including heuristics and optional LLM breakdown.
    """
    heur_score, heur_breakdown = heuristic_score(text, keywords)
    llm = None
    if enable_llm:
        try:
            llm = llm_quality_assessment(text, product_title=product_title, features=features, keywords=keywords)
        except Exception:
            llm = None

    # combine: if LLM provided and has overall_score, average them; else use heuristic
    if llm and isinstance(llm, dict) and llm.get("overall_score") is not None:
        try:
            overall = float(llm["overall_score"])
            combined = round((heur_score * 0.5) + (overall * 0.5), 1)
        except Exception:
            combined = heur_score
    else:
        combined = heur_score

    result = {
        "combined_score": combined,
        "heuristic_score": heur_score,
        "heuristic_breakdown": heur_breakdown,
        "llm_assessment": llm
    }
    return result