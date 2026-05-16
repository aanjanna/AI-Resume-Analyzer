import streamlit as st
import PyPDF2
import os
from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- STREAMLIT PAGE CONFIG ---
st.set_page_config(page_title="AI Resume Critiquer", page_icon="📃", layout="centered")

st.title("AI Resume Critiquer")
st.markdown("Upload your resume and get AI-powered feedback tailored to your needs!")

# Fetch Gemini API Key and initialize Client
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    st.error("Missing Gemini API Key! Please check your .env file.")
    st.stop()

# Initialize the official Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)

# --- UI INPUTS ---
uploaded_file = st.file_uploader("Upload your resume (PDF or TXT)", type=["pdf", "txt"])
job_role = st.text_input("Enter the job role that you are targeting (optional).")
analyze = st.button("Analyze Resume")

# --- TEXT EXTRACTION FUNCTIONS ---
def extract_text_from_pdf(file_object):
    pdf_reader = PyPDF2.PdfReader(file_object)
    text = ""
    for page in pdf_reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + '\n'
    return text

def extract_text_from_file(uploaded_file):
    if uploaded_file.type == "application/pdf":
        return extract_text_from_pdf(uploaded_file)
    else:
        return uploaded_file.read().decode("utf-8")

# --- CORE LOGIC ---
if analyze:
    if not uploaded_file:
        st.warning("Please upload a file before triggering the analysis.")
        st.stop()

    try:
        with st.spinner("AI is analyzing your resume..."):
            file_content = extract_text_from_file(uploaded_file)

            if not file_content.strip():
                st.error("The uploaded file appears to be empty or unreadable.")
                st.stop()

            # Construct the prompt
            prompt = f"""Please analyze this resume and provide constructive feedback.
            Focus on the following aspects:
            1. Content clarity and impact
            2. Skills presentation
            3. Experience description
            4. Specific improvements for {job_role if job_role.strip() else 'general job applications'}

            Resume content:
            {file_content}

            Please provide your analysis in a clear, structured format with specific recommendations."""

            # Call Gemini 2.5 Flash (Free Tier)
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            
            # Display output
            st.success("Analysis Complete!")
            st.markdown("### 📊 Analysis Results")
            st.markdown(response.text)
            
    except Exception as e:
        st.error(f"An error occurred: {str(e)}")