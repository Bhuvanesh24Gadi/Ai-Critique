import streamlit as st
import PyPDF2
import io
import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the Google API Key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Configure the Gemini API
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)
else:
    st.error("GOOGLE_API_KEY not found in environment. Please set it in your .env file.")
    st.stop()


st.set_page_config(page_title="AI Resume Critique", page_icon="📃", layout="centered")

st.title("AI Resume Critique")
st.markdown("Upload your resume and get AI-powered feedback tailored to your needs!")


uploaded_file = st.file_uploader("Upload your resume (PDF or TXT)", type=["pdf", "txt"])
job_role = st.text_input("Enter the job role you're targetting (optional)")

analyze = st.button("Analyse Resume")

def extract_text_from_pdf(pdf_file):
    """Extracts text from a PDF file object."""
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def extract_text_from_file(uploaded_file):
    """Extracts text from an uploaded file (PDF or TXT)."""
    if uploaded_file.type == "application/pdf":
        # Use io.BytesIO to treat the uploaded file's bytes as a file-like object
        return extract_text_from_pdf(io.BytesIO(uploaded_file.read()))
    
    # For TXT files
    return uploaded_file.read().decode("utf-8")
    

if analyze and uploaded_file:
    with st.spinner("Analyzing your resume..."):
        try:
            file_content = extract_text_from_file(uploaded_file)

            if not file_content.strip():
                st.error("File does not have any content...")
                st.stop()
            
            # Define the job role text
            target_role = job_role if job_role else 'general job applications'

            # Construct the prompt for the Gemini model
            prompt = f"""Please analyze this resume and provide constructive feedback.
            Focus on the following aspects:
            1. Content clarity and impact
            2. Skills presentation
            3. Experience description
            4. Specific improvements for {target_role}

            Resume content:
            ---
            {file_content}
            ---

            Please provide your analysis in a clear, structured format with specific recommendations.
            Use Markdown for formatting (e.g., headings, bullet points).
            """

            # Define the system instruction for the model
            system_prompt = "You are an expert resume reviewer with many years of experience in HR and recruitment."

            # Initialize the Gemini model
            model = genai.GenerativeModel(
                model_name="gemini-2.5-flash-lite",
                system_instruction=system_prompt
            )

            # Generate the analysis
            response = model.generate_content(prompt)

            # Display the results
            st.markdown("### Analysis Results")
            st.markdown(response.text)

        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            st.error("This might be due to an issue with the API key, the file, or the model. Please check your console for more details.")

elif analyze and not uploaded_file:
    st.warning("Please upload a resume file to analyze.")