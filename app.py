import streamlit as st
import pdfplumber
import pandas as pd
from groq import Groq

# -----------------------------
# ADD YOUR GROQ API KEY HERE
# -----------------------------
client = Groq(
    api_key="your_api_key_here"
)

# -----------------------------
# Extract text from PDF
# -----------------------------
def extract_pdf(file):

    text = ""

    with pdfplumber.open(file) as pdf:

        for page in pdf.pages:

            t = page.extract_text()

            if t:
                text += t + "\n"

    return text


# -----------------------------
# Extract text from Excel
# -----------------------------
def extract_excel(file):

    df = pd.read_excel(file)

    text = ""

    for col in df.columns:

        text += " ".join(df[col].astype(str)) + " "

    return text


# -----------------------------
# AI Question Generator
# -----------------------------
def generate_questions_llm(text, difficulty, qtype, num):

    text = text[:8000]

    prompt = f"""
You are an experienced exam paper setter.

Generate {num} {difficulty} level {qtype} questions from the syllabus.

Rules:
- Questions must be exam oriented
- Avoid repeating questions

If MCQ:
- Give 4 options (A,B,C,D)
- Display each option on a new line
- DO NOT show the correct answer

If Short Answer:
-  Provide question only
- DO NOT include answer

Syllabus:
{text}
"""

    response = client.chat.completions.create(

        model="llama-3.1-8b-instant",

        messages=[
            {"role": "user", "content": prompt}
        ],

        temperature=0.7

    )

    return response.choices[0].message.content


# -----------------------------
# STREAMLIT UI
# -----------------------------

st.set_page_config(
    page_title="AI Question Paper Generator",
    page_icon="📚",
    layout="centered"
)

st.title("📚 AI Question Paper Generator")

st.write("Upload syllabus and generate exam questions using AI")

# Upload syllabus
file = st.file_uploader(
    "Upload Syllabus (PDF / Excel)",
    type=["pdf", "xlsx"]
)

# Difficulty selection
difficulty = st.selectbox(
    "Select Difficulty",
    ["Easy", "Medium", "Hard"]
)

# Question type
qtype = st.selectbox(
    "Select Question Type",
    ["MCQ", "Short Answer"]
)

# Number of questions
num = st.slider(
    "Number of Questions",
    min_value=1,
    max_value=20,
    value=10
)


# -----------------------------
# GENERATE QUESTIONS BUTTON
# -----------------------------
if st.button("Generate Questions"):

    if file is not None:

        if file.name.endswith(".pdf"):
            text = extract_pdf(file)

        else:
            text = extract_excel(file)

        with st.spinner("AI is generating questions..."):

            result = generate_questions_llm(
                text,
                difficulty,
                qtype,
                num
            )

        st.subheader("Generated Questions")

        st.text(result)

        # Download option
        st.download_button(
            label="Download Questions",
            data=result,
            file_name="question_paper.txt",
            mime="text/plain"
        )

    else:

        st.error("Please upload syllabus file")
        