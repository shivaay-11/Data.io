import streamlit as st
from PIL import Image
import base64

# --- Page config ---
st.set_page_config(page_title="About - DATA.IO", layout="centered")

# --- Main Content ---
st.markdown("""
    <h1 style="text-align: center; margin-top: 10px;">ℹ️ About DATA.IO</h1>

    <p style="text-align: center; font-size:18px; max-width: 800px; margin: auto;">
        <b>DATA.IO</b> is your intelligent assistant for transforming unstructured 
        information into clean, usable data. Whether it's AI-generated responses, 
        tables, or documents, DATA.IO helps you convert them into Excel-ready formats 
        with just a few clicks.
    </p>

    <h3 style="text-align: center;">🚀 What We Do</h3>
    <ul style="text-align: center; font-size:16px; max-width: 700px; margin: auto;">
        <li>Convert AI outputs and tables into Excel files effortlessly</li>
        <li>Extract structured data from PDFs and documents</li>
        <li>Simplify repetitive data entry tasks for professionals and teams</li>
    </ul>

    <h3 style="text-align: center;">💡 Why DATA.IO</h3>
    <p style="text-align: center; font-size:18px; max-width: 800px; margin: auto;">
        Our mission is to <b>make data entry smarter and faster</b>. By combining 
        automation with AI, we reduce human effort in handling repetitive tasks so 
        you can focus on insights, not formatting.
    </p>

    <hr style="border-color: #555; max-width: 600px;">

    <p style="text-align: center; font-size:14px; color: #888;">
        Made with ❤️ using Streamlit
    </p>
""", unsafe_allow_html=True)
