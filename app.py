import streamlit as st
import os
from src.graph import run_workflow

st.set_page_config(page_title="GST Compliance Agent", layout="wide")

st.title("AI-Powered GST Compliance & Invoice Validation Agent")
st.markdown("Upload an invoice to automatically extract data, validate tax math, check HSN classifications, and verify GST rules compliance using RAG.")

api_key = st.sidebar.text_input("Gemini API Key", type="password")
if api_key:
    os.environ["GOOGLE_API_KEY"] = api_key

uploaded_file = st.file_uploader("Upload Invoice (Image/PDF)", type=["png", "jpg", "jpeg", "pdf"])

if uploaded_file and api_key:
    if st.button("Analyze Invoice"):
        with st.spinner("Agents are processing the invoice..."):
            try:
                # Basic mime type handling
                mime_type = "image/jpeg"
                if uploaded_file.name.lower().endswith(".png"):
                    mime_type = "image/png"
                elif uploaded_file.name.lower().endswith(".pdf"):
                    mime_type = "application/pdf"
                
                # We need to make sure the pdf is parsed correctly by gemini. 
                # Gemini vision supports application/pdf natively now.
                file_bytes = uploaded_file.read()
                
                result = run_workflow(file_bytes, mime_type)
                
                st.success("Analysis Complete!")
                
                # Display Results
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Extracted JSON Data")
                    st.json(result["invoice_data"].model_dump())
                    
                with col2:
                    st.subheader("Compliance Report Generator Output")
                    st.markdown(result["final_report"])
                    
            except Exception as e:
                st.error(f"An error occurred: {e}")
elif uploaded_file and not api_key:
    st.warning("Please enter your Gemini API Key in the sidebar.")
