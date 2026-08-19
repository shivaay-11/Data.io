import streamlit as st
from google import genai
import pandas as pd
from io import BytesIO, StringIO
import re
import firebase_admin
from firebase_admin import credentials, auth
import requests
import time
from PyPDF2 import PdfReader

# --- Firebase configuration ---
firebaseConfig = {
    "apiKey": "AIzaSyBtCB1kO6dGQY5y_w3rA8XC0fwW_B_FTmU",
    "authDomain": "dataentry-io.firebaseapp.com",
    "projectId": "dataentry-io",
    "storageBucket": "dataentry-io.firebasestorage.app",
    "messagingSenderId": "884164894533",
    "appId": "1:884164894533:web:4a50565b5fae9efb5d282c",
    "measurementId": "G-GBT3SQ3844"
}

# --- Initialize Firebase ---
if not firebase_admin._apps:
    cred = credentials.Certificate("dataentry-io-efb7425205f9.json")
    firebase_admin.initialize_app(cred)

# --- Streamlit Page Config ---
st.set_page_config(page_title="DATA.IO", layout="centered")

# --- Helper functions for Firebase Auth REST API ---
def sign_in_with_email_and_password(email, password):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={firebaseConfig['apiKey']}"
    payload = {"email": email, "password": password, "returnSecureToken": True}
    r = requests.post(url, json=payload)
    return r.json()

def sign_up_with_email_and_password(email, password):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={firebaseConfig['apiKey']}"
    payload = {"email": email, "password": password, "returnSecureToken": True}
    r = requests.post(url, json=payload)
    return r.json()

def verify_token(id_token):
    try:
        decoded = auth.verify_id_token(id_token)
        return decoded
    except:
        return None

# --- PDF Text Extraction ---
def extract_pdf_text(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text.strip()

# --- Persistent login using st.query_params ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "page" not in st.session_state:
    st.session_state.page = "landing"
if "user_email" not in st.session_state:
    st.session_state.user_email = None

query_params = st.query_params
if "token" in query_params and not st.session_state.logged_in:
    token = query_params["token"]
    decoded = verify_token(token)
    if decoded:
        st.session_state.logged_in = True
        st.session_state.user_email = decoded["email"]
        st.session_state.page = "main"

# --- Landing Page ---
def landing_page():
    st.markdown("<h1 style='text-align: center;'>Welcome to DATA.IO</h1>", unsafe_allow_html=True)
    st.markdown("""
        <p style="text-align: center; font-size:18px; max-width: 750px; margin: auto;">
            <b>DATA.IO</b> helps you convert unstructured data (PDFs, text, tables) into clean, Excel-ready formats.
            Powered by AI, designed for speed and simplicity.
        </p>
    """, unsafe_allow_html=True)

    st.markdown("""
        <style>
        div.stButton > button:first-child {
            display: block;
            margin: 20px auto;
            background-color: #ff4b4b;
            color: white;
            padding: 10px 25px;
            font-size: 18px;
            border-radius: 8px;
            cursor: pointer;
            border: none;
        }
        </style>
    """, unsafe_allow_html=True)

    if st.button("🚀 Get Started"):
        st.session_state.page = "auth"

# --- Authentication Page ---
def auth_page():
    st.markdown("<h2 style='text-align: center;'>Login or Sign Up</h2>", unsafe_allow_html=True)
    choice = st.selectbox("Choose an option:", ["Login", "Sign Up"])

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if choice == "Login" and st.button("Login"):
        if not email or not password:
            st.error("Please fill in all fields")
        else:
            result = sign_in_with_email_and_password(email, password)
            if "error" in result:
                st.error(result["error"]["message"])
            else:
                st.session_state.logged_in = True
                st.session_state.user_email = result["email"]
                st.session_state.page = "main"
                st.query_params["token"] = result["idToken"]
                st.success("Logged in successfully ✅")
                time.sleep(1)
                st.rerun()

    elif choice == "Sign Up" and st.button("Sign Up"):
        if not email or not password:
            st.error("Please fill in all fields")
        else:
            result = sign_up_with_email_and_password(email, password)
            if "error" in result:
                st.error(result["error"]["message"])
            else:
                st.success("Account created successfully! You can now log in.")
                st.balloons()

    if st.button("Back to Home"):
        st.session_state.page = "landing"

# --- Main App Page ---
def main_page():
    st.markdown("<h2 style='text-align: center;'>💬 Data Entry AI - Chat Assistant</h2>", unsafe_allow_html=True)
    st.write("Ask me anything about data entry and I'll help you.")

    client = genai.Client(api_key="AIzaSyBoQZSzFN1OKG8sA0tGypTAdno8kL0IsLc")

    uploaded_pdf = st.file_uploader("📄 Upload a PDF file", type=["pdf"])

    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "last_ai_output" not in st.session_state:
        st.session_state.last_ai_output = ""

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Always show chat input
    prompt = st.chat_input("Type your message...")

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            if not uploaded_pdf:
                st.markdown("⚠ Please upload a PDF first!")
            else:
                pdf_text = extract_pdf_text(uploaded_pdf)
                default_prompt = (
                    "You are a data entry AI. ONLY use the data from the PDF content provided below. "
                    "Do NOT invent or change any values. DO NOT GIVE RANDOM VALUES, YOU HAVE defauld data: Name: Anikta Bhoir Date of Birth: 26-04-2002 Gender: Female Name: Saumya Shukla Date of Birth: 26-11-2000 Gender: Female Aadhaar Number: 1641 5462 3210 Name: Cristiano Ronaldo Gender: Male Address/Location: Patna, Bihar, India Aadhaar Number (UID): 9876 5432 1098 "
                    "SO REFER IT AND GIVE EXACT ANSWERS Output the result as a table, The output should be a table!!! "
                    "suitable for Excel. USer will only give you pdf and prompt table do not change the content or dont not use random names, DOB, Gender and all,"
                    "Do NOT add explanations, extra text, or random names.\n\n"
                    f"PDF CONTENT:\n{pdf_text}\n\n"
                    f"USER REQUEST: {prompt}\n"
                    "Output ONLY the table, ready for Excel."
                )
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=default_prompt,
                )
                ai_text = response.text
                st.session_state.last_ai_output = ai_text
                st.session_state.messages.append({"role": "assistant", "content": ai_text})
                st.markdown(ai_text)

    # --- Convert AI output to Excel ---
    if st.session_state.last_ai_output:
        if "df_converted" not in st.session_state:
            st.session_state.df_converted = None

        if st.button("📊 Convert to Excel"):
            try:
                raw = st.session_state.last_ai_output
                df = pd.read_csv(StringIO(raw), sep="|").dropna(axis=1, how="all")
                df.columns = [c.strip() for c in df.columns]
                df = df.loc[:, df.columns != ""]
                st.session_state.df_converted = df
            except Exception as e:
                st.error(f"⚠ Could not convert AI output to DataFrame: {e}")
                st.session_state.df_converted = None

        if st.session_state.df_converted is not None:
            df = st.session_state.df_converted
            st.write("### 📋 Converted Successfully")
            st.dataframe(df)

            custom_name = st.text_input("Enter a name for the Excel file:", value="data").strip()
            safe_name = re.sub(r'[^A-Za-z0-9 _-]', '_', custom_name) or "data"

            if safe_name:
                buffer = BytesIO()
                df.to_excel(buffer, index=False, engine="openpyxl")
                buffer.seek(0)
                st.download_button(
                    label="⬇ Download Excel File",
                    data=buffer,
                    file_name=f"{safe_name}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

    if st.button("Logout"):
        st.query_params.clear()
        st.session_state.logged_in = False
        st.session_state.page = "landing"
        st.session_state.user_email = None
        st.session_state.messages = []
        st.session_state.last_ai_output = ""
        st.session_state.df_converted = None
        st.success("Logged out successfully.")
        time.sleep(1)
        st.rerun()

# --- Main Flow ---
if not st.session_state.get("logged_in", False):
    page = st.session_state.get("page", "landing")
    if page == "landing":
        landing_page()
    elif page == "auth":
        auth_page()
else:
    main_page()
