import streamlit as st
import pandas as pd
from excelai import generate_ecommerce_copy
import csv
import io

# Define CSV template columns
TEMPLATE_COLUMNS = ["Product Name", "Category", "Brand", "Price", "Description"]
UPLOAD_LIMIT = 10

def bulk_upload_ui():
    st.subheader("📦 Bulk Product Upload")
    st.write("Download the CSV template, fill it with up to **10 products**, and re-upload here.")

    # Step 1: Download template
    st.write("**Step 1: Download CSV Template**")
    template_df = pd.DataFrame({
        "Product Title": ["Example: Waterproof Hiking Backpack"],
        "Feature Bullets": ["- 40L capacity\n- Lightweight and durable\n- Waterproof material"],
        "Tone": ["neutral / friendly / luxury / adventurous / professional"]
    })
    st.download_button(
        label="Download Template CSV",
        data=template_df.to_csv(index=False),
        file_name="product_template.csv",
        mime="text/csv"
    )

    # Step 2: Upload filled template
    st.write("**Step 2: Upload Filled CSV**")
    uploaded_file = st.file_uploader("Upload your completed template", type=["csv"])

    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            print(str(df))
            # Validate columns
#            if list(df.columns) != TEMPLATE_COLUMNS:
#                st.error(f"❌ Invalid columns. Expected: {TEMPLATE_COLUMNS}")
#                return

            # Validate row limit
            if len(df) > UPLOAD_LIMIT:
                st.error(f"❌ Too many products! Limit is {UPLOAD_LIMIT}, but you uploaded {len(df)}.")
                return

            st.success(f"✅ Uploaded {len(df)} products successfully!")
            st.dataframe(df)
            
            if st.button("Generate Bulk Copy"):
                bulk_results = []
                with st.spinner("Generating content for all products..."):
                    for _, row in df.iterrows():
                        result = generate_ecommerce_copy(
                            row["Product Title"], 
                            row["Feature Bullets"], 
                            row.get("Tone", "neutral")
                        )
                        bulk_results.append(result)
                st.success("🎉 Bulk copy generation completed!")
                # Display results
                for idx, res in enumerate(bulk_results, 1):
                    st.markdown(f"### Product {idx}: {df.iloc[idx-1]['Product Title']}")
                    for t in res["scored"]["titles"]:
                        st.write(f"- {t['text']} (Score: {t['score']['combined_score']}/100)")
                    st.markdown("---")                

                # --- Export results to CSV ---
                output = io.StringIO()
                writer = csv.writer(output)
                writer.writerow(["Product Title", "Generated Titles", "Generated Descriptions", "Generated Ads", "SEO Tags"])

                for idx, res in enumerate(bulk_results):
                    row = df.iloc[idx]
                    titles = " | ".join([t["text"] for t in res["scored"]["titles"]])
                    descriptions = " | ".join([d["text"] for d in res["scored"]["descriptions"]])
                    ads = " | ".join([a["text"] for a in res["scored"]["ads"]])
                    seo_tags = ", ".join(res["structured"]["seo_tags"])
                    writer.writerow([row["Product Title"], titles, descriptions, ads, seo_tags])

                st.download_button(
                    label="📤 Download Bulk Results as CSV",
                    data=output.getvalue(),
                    file_name="bulk_results.csv",
                    mime="text/csv"
                )


        except Exception as e:
            st.error(f"Error reading file: {e}")