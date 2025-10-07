import openai
from quality import evaluate_content_quality

def generate_ecommerce_copy(product_title, feature_bullets, tone="neutral", enable_llm=False):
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
        2. Long (3–5 sentences, features + emotional appeal + CTA)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  .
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
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert ecommerce copywriter."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        #outputs[section] = response['choices'][0]['message']['content']
        outputs[section] = response.choices[0].message.content
        print("****I am in a new line****")
        if (outputs[section] != ""):
            print(outputs[section])

    # Post-process into structured dict
    structured_output = {
        "titles": outputs["titles"].split("\n"),  # 3 variants
        "descriptions": outputs["descriptions"].split("\n"),  # short + long
        "ads": outputs["ads"].split("\n"),  # 3 ad formats
        "seo_tags": [tag.strip() for tag in outputs["seo"].split(",") if tag.strip()]
    }
    # Build keywords list from SEO tags if present (or pass empty)
    keywords = structured_output.get("seo_tags", [])

    # Score each output piece
    scored = {
        "titles": [],
        "descriptions": [],
        "ads": []
    }

    # Titles
    for t in structured_output["titles"]:
#        s = score_copy(t, keywords=keywords, product_title=product_title, features=feature_bullets, enable_llm=enable_llm)
        s = evaluate_content_quality(t, " ".join(feature_bullets.split("\n")), enable_llm=enable_llm)
        scored["titles"].append({"text": t, "score": {
            "combined_score": round(s["final_score"] * 100, 1),  # scale 0–100
            **s["breakdown"]
        }})
        print("Title: " + str(s["final_score"])+" "+ str(s["breakdown"]))

    # Descriptions (short + long)
    for d in structured_output["descriptions"]:
#        s = score_copy(d, keywords=keywords, product_title=product_title, features=feature_bullets, enable_llm=enable_llm)
        print("Old line: " + d + "END")
#        if((d == "**Short Description:**") or (d == "**Short Product Description:**") or ("Description:**" in d)):
        if(("Description:**" in d) or (d == '')):
            scored["descriptions"].append({"text": d, "score": {}})
        else:
            s = evaluate_content_quality(product_title, d, enable_llm=enable_llm)
            scored["descriptions"].append({"text": d, "score": {
                "combined_score": round(s["final_score"] * 100, 1),
                **s["breakdown"]
            }})
            print("New line: " + str(s["final_score"])+" "+ str(s["breakdown"]))
#        else:
#            scored["descriptions"].append({"text": d, "score": {
#                "combined_score": round(s["final_score"] * 100, 1),
#                **s["breakdown"]
#            }})

    # Ads
    for a in structured_output["ads"]:
#        s = score_copy(a, keywords=keywords, product_title=product_title, features=feature_bullets, enable_llm=enable_llm)
        s = evaluate_content_quality(product_title, a, enable_llm=enable_llm)
        scored["ads"].append({"text": a, "score": {
            "combined_score": round(s["final_score"] * 100, 1),  # scale 0–100
            **s["breakdown"]
        }})

    # Attach overall SEO tag scoring
    seo_text = ", ".join(keywords)
    print("SEO: "+seo_text)
#    seo_score = score_copy(seo_text, keywords=keywords, product_title=product_title, features=feature_bullets, enable_llm=enable_llm)
    seo_score = evaluate_content_quality(product_title, " ".join(seo_text), enable_llm=enable_llm)
    scored["seo_tags"] = {"tags": keywords, "score": {
            "combined_score": round(seo_score["final_score"] * 100, 1),
            **seo_score["breakdown"]
        }}  

    # Return both the structured outputs and scored insights
    return {
        "structured": structured_output,
        "scored": scored
    }




#    return structured_output





if __name__ == "__main__":
    product_title = "Glitter Showgirl Cupcake Toppers"
    feature_bullets = """
    - Handpicked
    - Supplies for making craft
    - Ships from California
    - Paper material
    """
    
    result = generate_ecommerce_copy(product_title, feature_bullets, tone="artloving")

    print("=== Title Variants ===")
    for t in result["titles"]:
        print("-", t)

    print("\n=== Descriptions ===")
    for d in result["descriptions"]:
        print("-", d)

    print("\n=== Ads ===")
    for a in result["ads"]:
        print("-", a)

    print("\n=== SEO Tags ===")
    print(result["seo_tags"])
