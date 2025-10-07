import streamlit as st
from ecommerce_ai import generate_ecommerce_copy  # your function from previous snippet

# --- Page setup ---
st.set_page_config(
    page_title="E-commerce AI Copilot",
    layout="wide"
)
st.title("🛒 E-commerce AI Copilot")
st.markdown("Generate product listings, descriptions, ad copy, and SEO tags from minimal input.")

# --- Sidebar inputs ---
st.sidebar.header("Product Input")
product_title = st.sidebar.text_input("Product Title", "Waterproof Hiking Backpack")
feature_bullets = st.sidebar.text_area(
    "Feature Bullets (one per line)", 
    "- 40L capacity\n- Lightweight and durable\n- Waterproof material\n- Breathable straps\n- Multiple compartments"
)
tone = st.sidebar.selectbox("Brand Tone", ["neutral", "friendly", "luxury", "adventurous", "professional"])

# --- Generate Button ---
if st.button("Generate AI Copy"):
    if not product_title.strip() or not feature_bullets.strip():
        st.warning("Please provide a product title and at least one feature bullet.")
    else:
        with st.spinner("Generating AI copy..."):
            # Call your AI function
            result = generate_ecommerce_copy(product_title, feature_bullets, tone)

        # --- Display results in tabs ---
        tabs = st.tabs(["Titles", "Descriptions", "Ads", "SEO Tags"])

        # Titles Tab
        with tabs[0]:
            st.subheader("Title Variants")
            for idx, t in enumerate(result["titles"], 1):
                st.markdown(f"**{idx}.** {t}")

        # Descriptions Tab
        with tabs[1]:
            st.subheader("Product Descriptions")
#            st.markdown("**Short:**")
#            st.write(result["descriptions"][0])
#            st.markdown("**Long:**")
#            st.write(result["descriptions"][1])
            st.write(result["descriptions"][0] + " " + result["descriptions"][1])
            st.write(result["descriptions"][3] + " " + result["descriptions"][4])

        # Ads Tab
        with tabs[2]:
            st.subheader("Ad & Social Copy")
            for idx, a in enumerate(result["ads"], 1):
#                st.markdown(f"**{idx}.** {a}")
                st.markdown(f"{a}")

        # SEO Tags Tab
        with tabs[3]:
            st.subheader("SEO Keywords / Tags")
            st.write(", ".join(result["seo_tags"]))

# --- Footer ---
st.markdown("---")
st.markdown("Built with ❤️ using OpenAI GPT & Streamlit")
