import streamlit as st
import hashlib
from excelai import generate_ecommerce_copy
from quality import quality_label

# long explanation text used in the info callout
SCORE_EXPLANATIONS = {
    "combined_score": """
**Combined Quality Score (0–100)** — A single metric summarizing content quality across:
- **Formatting & punctuation** (casing, punctuation, grammar)
- **Length appropriateness** (title/description length best practices)
- **Readability** (Flesch Reading Ease; easier = better)
- **Heuristics** (keyword presence, clarity, uniqueness)
- **Optional LLM review** (if enabled)

**Interpretation**
- 🟢 75–100 → Ready to publish
- 🟡 50–74 → Needs improvement
- 🔴 0–49 → Significant revision recommended
""",
    # keep your shorter metric explanations if desired
}

def render_score_with_tooltip(score: float, explanation: str, label: str):
    tooltip_html = f"""
    <div style="display: flex; align-items: center;">
        <strong>{label}: {score:.1f} / 100</strong>
        <span style="margin-left:6px; cursor: help; position: relative; display: inline-block;">
            <span style="
                display:inline-block;
                width:18px;
                height:18px;
                border-radius:50%;
                background:#ddd;
                color:#333;
                text-align:center;
                font-size:12px;
                line-height:18px;
                font-weight:bold;
            ">i</span>
            <span style="
                visibility: hidden;
                width: 260px;
                background-color: #555;
                color: #fff;
                text-align: left;
                border-radius: 6px;
                padding: 8px;
                position: absolute;
                z-index: 1;
                bottom: 125%;
                left: 50%;
                margin-left: -130px;
                opacity: 0;
                transition: opacity 0.3s;
                font-size: 12px;
            ">
                {explanation}
            </span>
        </span>
    </div>
    <style>
    span[style*="cursor: help"]:hover span:last-child {{
        visibility: visible !important;
        opacity: 1 !important;
    }}
    </style>
    """
    st.markdown(tooltip_html, unsafe_allow_html=True)

def stable_uid_from_text(text: str, maxlen: int = 8) -> str:
    """Return a short stable id derived from the text (used to create unique widget keys)."""
    return hashlib.md5(text.encode("utf-8")).hexdigest()[:maxlen]

def show_score_help(score: float):
    """
    Show a help icon that users can click to reveal how the score is calculated.
    """
    if st.button("❔ What does this mean?", key=f"help_{score}"):
        st.info("""
        ### Combined Quality Score Explanation
        The **0–100 score** is a weighted blend of:
        - **Formatting & Punctuation** → Proper casing, punctuation, grammar
        - **Length Appropriateness** → Fits e-commerce best practices for titles/descriptions
        - **Readability** → Ease of understanding using Flesch Reading Ease
        - **Keyword Heuristics** → Keyword richness, clarity, uniqueness, persuasiveness
        - **LLM Review (optional)** → GPT-based evaluation of tone, persuasiveness, buyer appeal

        **How to interpret:**
        - 🟢 75–100 → High-quality, publish-ready
        - 🟡 50–74 → Acceptable but can improve
        - 🔴 0–49 → Weak; significant revision needed
        """)


# --- Page setup ---
st.set_page_config(
    page_title="Excelerator AI",
    layout="wide"
)
st.title("🛒 Excelerator AI")
st.markdown("Generate product listings, descriptions, ad copy, and SEO tags from minimal input.")

# --- Sidebar inputs ---
st.sidebar.header("Product Input")
product_title = st.sidebar.text_input("Product Title", "Waterproof Hiking Backpack")
feature_bullets = st.sidebar.text_area(
    "Feature Bullets (one per line)", 
    "- 40L capacity\n- Lightweight and durable\n- Waterproof material\n- Breathable straps\n- Multiple compartments"
)
tone = st.sidebar.selectbox("Brand Tone", ["neutral", "friendly", "luxury", "adventurous", "professional"])
enable_llm = st.sidebar.checkbox("Enable LLM quality feedback (costs tokens)", value=False)


# --- Generate Button ---
if st.button("Generate AI Copy"):
    if not product_title.strip() or not feature_bullets.strip():
        st.warning("Please provide a product title and at least one feature bullet.")
    else:
        with st.spinner("Generating AI copy..."):
            # Call your AI function
            response = generate_ecommerce_copy(product_title, feature_bullets, tone, enable_llm=enable_llm)
#            response = generate_ecommerce_copy(product_title, feature_bullets, tone)

        structured = response["structured"]
        scored = response["scored"]

        # --- Display results in tabs ---
        tabs = st.tabs(["Titles", "Descriptions", "Ads", "SEO Tags"])

        def click_me():
            #st.session_state[state_key] = not st.session_state[state_key]
            st.write(SCORE_EXPLANATIONS["combined_score"])
            print("!!!I GOT HERE!!!")


        # Titles Tab
        with tabs[0]:
            st.subheader("Title Variants (score shown)")
            for item in scored["titles"]:
                text = item["text"]
                score = float(item["score"]["combined_score"])
                explanation = (
                    "This score is a single metric summarizing content quality across "
                    "Formatting & punctuation (casing, punctuation, grammar), "
                    "Length appropriateness (title/description length best practices), "
                    "Readability (Flesch Reading Ease; easier = better), and "
                    "Heuristics (keyword presence, clarity, uniqueness). "
                    "🟢 75–100 = strong (ready to publish), "
                    "🟡 50–74 = fair (needs improvement), "
                    "🔴 below 50 = weak (needs significant change)."
                )
                render_score_with_tooltip(score, explanation, "Title Score")
                st.write(text)
            

#                st.markdown(f"**Score: {score} / 100**")
#                show_score_help(score)
#                st.write(text)
                # show breakdown on expander
#                with st.expander("See quality breakdown"):
#                    st.json(item["score"])

        # Descriptions Tab
        with tabs[1]:
            st.subheader("Product Descriptions")
            for item in scored["descriptions"]:
                if(("Description:**" in item["text"]) or (item["text"] == '')):
                    st.write(item["text"])
                else:
#                    st.markdown(f"**Score: {item['score']['combined_score']} / 100**")
#                    st.write(item["text"])

                    score = float(item["score"]["combined_score"])
                    explanation = (
                        "This score is a single metric summarizing content quality across "
                        "Formatting & punctuation (casing, punctuation, grammar), "
                        "Length appropriateness (title/description length best practices), "
                        "Readability (Flesch Reading Ease; easier = better), and "
                        "Heuristics (keyword presence, clarity, uniqueness). "
                        "🟢 75–100 = strong (ready to publish), "
                        "🟡 50–74 = fair (needs improvement), "
                        "🔴 below 50 = weak (needs significant change)."
                    )
                    render_score_with_tooltip(score, explanation, "Score")
                    st.write(item["text"])

#                with st.expander("See quality breakdown"):
#                   st.json(item["score"])

        # Ads Tab
        with tabs[2]:
            st.subheader("Ad & Social Copy")
            for item in scored["ads"]:
                if(("Instagram" in item["text"]) or ("Facebook" in item["text"]) or ("Tagline" in item["text"])):
#                    st.markdown(f"**Score: {item['score']['combined_score']} / 100**")
                    score = float(item["score"]["combined_score"])
                    explanation = (
                        "This score is a single metric summarizing content quality across "
                        "Formatting & punctuation (casing, punctuation, grammar), "
                        "Length appropriateness (title/description length best practices), "
                        "Readability (Flesch Reading Ease; easier = better), and "
                        "Heuristics (keyword presence, clarity, uniqueness). "
                        "🟢 75–100 = strong (ready to publish), "
                        "🟡 50–74 = fair (needs improvement), "
                        "🔴 below 50 = weak (needs significant change)."
                    )
                    render_score_with_tooltip(score, explanation, "Score")
                st.write(item["text"])
#                with st.expander("See quality breakdown"):
#                    st.json(item["score"])

        # SEO Tags Tab
        with tabs[3]:
            st.subheader("SEO Keywords / Tags")
#            st.markdown(f"**SEO Tag Score: {scored['seo_tags']['score']['combined_score']} / 100**")
            score = float(scored['seo_tags']["score"]["combined_score"])
            explanation = (
                "This score is a single metric summarizing content quality across "
                "Formatting & punctuation (casing, punctuation, grammar), "
                "Length appropriateness (title/description length best practices), "
                "Readability (Flesch Reading Ease; easier = better), and "
                "Heuristics (keyword presence, clarity, uniqueness). "
                "🟢 75–100 = strong (ready to publish), "
                "🟡 50–74 = fair (needs improvement), "
                "🔴 below 50 = weak (needs significant change)."
            )
            render_score_with_tooltip(score, explanation, "SEO Tag Score")
            st.write(f"{scored['seo_tags']['tags'][0]}")
#            with st.expander("See SEO details"):
#                st.json(scored['seo_tags'])

# --- Footer ---
st.markdown("---")
st.markdown("Built with ❤️ using OpenAI GPT & Streamlit")