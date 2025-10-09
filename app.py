import streamlit as st
import hashlib
import csv
from excelai import generate_ecommerce_copy
from quality import quality_label
from datetime import datetime

# Inject CSS for centering

def store_feedback(uid: str, text: str, score: float, feedback_type: str):
    """
    Callback fired by the button. Persist feedback and set session state so the UI
    shows a confirmation after rerun.
    """
    # Store in session_state so UI can show it immediately after rerun
    st.session_state[uid] = feedback_type

    # Append to a local CSV (works on Streamlit Cloud for runtime persistence;
    # consider replacing with external storage for production)
    try:
        with open("feedback_log.csv", "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([datetime.utcnow().isoformat(), uid, text, score, feedback_type])
    except Exception as e:
        # If writing fails, keep a buffered copy in session_state
        buf = st.session_state.get("_feedback_buffer", [])
        buf.append((datetime.utcnow().isoformat(), uid, text, score, feedback_type))
        st.session_state["_feedback_buffer"] = buf

def render_page(resp):
    structured = resp["structured"]
    scored = resp["scored"]

    # --- Display results in tabs ---
    subtab_names = ["Titles", "Descriptions", "Ads", "SEO Tags"]
    subtabs = st.tabs(subtab_names)

    if "feedback" not in st.session_state:
        st.session_state["feedback"] = {}

    # Initialize state
    if "active_tab_idx" not in st.session_state:
        st.session_state["active_tab_idx"] = 0
    
    # Force open the active tab based on session_state
    for i, subtab in enumerate(subtabs):
#        if i == st.session_state["active_tab_idx"]:
        with subtab:
            if (i == 3):
                st.subheader("SEO Keywords / Tags")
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
                uid = f"seo_tags"
                cols = st.columns([0.2, 0.1, 0.1, 0.6])
                with cols[0]:
                    render_score_with_tooltip(score, explanation, "Score")
                with cols[1]:
                    if st.button("👍", key=f"{uid}_up"):
                        st.session_state["feedback"][uid] = ("upvote", datetime.utcnow().isoformat())
                        st.session_state["active_tab_idx"] = 3
                        store_feedback(uid, "SEO Tags", score, "upvote")
                        st.rerun()
                with cols[2]:
                    if st.button("👎", key=f"{uid}_down"):
                        st.session_state["feedback"][uid] = ("downvote", datetime.utcnow().isoformat())
                        st.session_state["active_tab_idx"] = 3
                        store_feedback(uid, "SEO Tags", score, "downvote")
                        st.rerun()
                with cols[3]:
                    # Display feedback if exists 'feedback'
                    if uid in st.session_state['feedback']:
                        choice, ts = st.session_state["feedback"][uid]
                        msg = "✅ Useful" if choice == "upvote" else "❌ Not Useful"
                        st.markdown(f"*Feedback: {msg}*")
                st.write(f"{scored['seo_tags']['tags'][0]}")
            else:
                if (i == 2):
                    st.subheader("Ad & Social Copy")
                else:
                    st.subheader(f"{subtab_names[i]}")
                for j, item in enumerate(scored[subtab_names[i].lower()]):
                    text = item["text"]
                    if((i == 1) and (("Description:**" in text) or (text == ''))):
                        st.write(text)
                    else:
                        if(i == 2):
                            if (("Instagram" in text) or ("Facebook" in text) or ("Tagline" in text)):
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
                                uid = f"{subtab_names[i]}_{j}"
                                cols = st.columns([0.2, 0.1, 0.1, 0.6])
                                with cols[0]:
                                    render_score_with_tooltip(score, explanation, "Score")
                                with cols[1]:
                                    if st.button("👍", key=f"{uid}_up"):
                                        st.session_state["feedback"][uid] = ("upvote", datetime.utcnow().isoformat())
                                        st.session_state["active_tab_idx"] = 2
                                        store_feedback(uid, text, score, "upvote")
                                        st.rerun()
                                with cols[2]:
                                    if st.button("👎", key=f"{uid}_down"):
                                        st.session_state["feedback"][uid] = ("downvote", datetime.utcnow().isoformat())
                                        st.session_state["active_tab_idx"] = 2
                                        store_feedback(uid, text, score, "downvote")
                                        st.rerun()
                                with cols[3]:
                                    # Display feedback if exists 'feedback'
                                    if uid in st.session_state['feedback']:
                                        choice, ts = st.session_state["feedback"][uid]
                                        msg = "✅ Useful" if choice == "upvote" else "❌ Not Useful"
                                        st.markdown(f"*Feedback: {msg}*")
                            st.write(text)
                        else:
                            # Render both scores + text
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
                            uid = f"{subtab_names[i]}_{j}"
                            cols = st.columns([0.2, 0.1, 0.1, 0.6])
                            st.write(text)
                            with cols[0]:
                                render_score_with_tooltip(score, explanation, "Score")
                            with cols[1]:
                                if st.button("👍", key=f"{uid}_up"):
                                    st.session_state["feedback"][uid] = ("upvote", datetime.utcnow().isoformat())
                                    st.session_state["active_tab_idx"] = i
                                    store_feedback(uid, text, score, "upvote")
                                    st.rerun()
                            with cols[2]:
                                if st.button("👎", key=f"{uid}_down"):
                                    st.session_state["feedback"][uid] = ("downvote", datetime.utcnow().isoformat())
                                    st.session_state["active_tab_idx"] = i
                                    store_feedback(uid, text, score, "downvote")
                                    st.rerun()
                            with cols[3]:
                                # Display feedback if exists 'feedback'
                                if uid in st.session_state['feedback']:
                                    choice, ts = st.session_state["feedback"][uid]
                                    msg = "✅ Useful" if choice == "upvote" else "❌ Not Useful"
                                    st.markdown(f"*Feedback: {msg}*")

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

# --- Page setup ---
st.set_page_config(
    page_title="Excelerator AI",
    layout="wide"
)
st.title("🛒 Excelerator AI")
st.markdown("Generate product listings, descriptions, ad copy, and SEO tags from minimal input.")

tabs = st.tabs(["📝 Single Listing", "📦 Bulk Upload"])

with tabs[0]:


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
                st.session_state["results"] = response
                render_page(response)

    elif "results" in st.session_state:
        render_page(st.session_state["results"])
    else:
        st.session_state["results"] = {}

    # --- Footer ---
    st.markdown("---")
    st.markdown("Built with ❤️ using OpenAI GPT & Streamlit")

with tabs[1]:
    from bulk_upload import bulk_upload_ui
    bulk_upload_ui()