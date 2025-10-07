import openai

def generate_ecommerce_copy(product_title, feature_bullets, tone="neutral"):
    """
    Generate AI-powered ecommerce copy (titles, descriptions, ads, SEO tags)
    given a product title and 3-5 feature bullets.
    Returns a structured dictionary.
    """

    # Define the prompts
    prompts = {
        "titles": f"""
        Rewrite the product title into 3 variants:
        1. SEO-optimized
        2. Benefit-driven
        3. Clickworthy short version
        Keep under 60 characters, match tone: {tone}.
        Input:
        Title: {product_title}
        Features: {feature_bullets}
        """,

        "descriptions": f"""
        Write 2 product descriptions:
        1. Short (1–2 sentences, highlight benefit).
        2. Long (3–5 sentences, features + emotional appeal + CTA).
        Match tone: {tone}.
        Input:
        Title: {product_title}
        Features: {feature_bullets}
        """,

        "ads": f"""
        Create 3 ad/social captions:
        1. Instagram caption (<120 chars, emojis, hashtags).
        2. Facebook ad: Headline + Body (benefit + CTA).
        3. One-line tagline for banners.
        Match tone: {tone}.
        Input:
        Title: {product_title}
        Features: {feature_bullets}
        """,

        "seo": f"""
        Suggest 6–8 high-intent ecommerce keywords/tags
        based on the product details.
        Avoid filler like 'best' or 'cheap'.
        Input:
        Title: {product_title}
        Features: {feature_bullets}
        """
    }

    outputs = {}

    # Loop through prompts and fetch AI outputs
    for section, prompt in prompts.items():
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert ecommerce copywriter."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        outputs[section] = response['choices'][0]['message']['content']

    # Post-process into structured dict
    structured_output = {
        "titles": outputs["titles"].split("\n"),  # 3 variants
        "descriptions": outputs["descriptions"].split("\n"),  # short + long
        "ads": outputs["ads"].split("\n"),  # 3 ad formats
        "seo_tags": [tag.strip() for tag in outputs["seo"].split(",") if tag.strip()]
    }

    return structured_output
