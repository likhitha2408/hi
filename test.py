import streamlit as st
import tempfile
import os
from typing import List, Dict
from transformers import pipeline
from docx import Document
import PyPDF2

# Placeholder for IBM Granite API integration
def granite_simplify_clause(text: str) -> str:
    # Replace with actual IBM Granite API call
    return f"Simplified: {text}"

def granite_classify_document(text: str) -> str:
    # Replace with actual IBM Granite API call
    return "NDA"  # Example

def extract_text_from_pdf(file) -> str:
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def extract_text_from_docx(file) -> str:
    doc = Document(file)
    return "\n".join([para.text for para in doc.paragraphs])

def extract_text(file, filetype: str) -> str:
    if filetype == "pdf":
        return extract_text_from_pdf(file)
    elif filetype == "docx":
        return extract_text_from_docx(file)
    elif filetype == "txt":
        return file.read().decode("utf-8")
    else:
        return ""

def split_into_clauses(text: str) -> List[str]:
    # Simple split by newlines or semicolons; can be improved
    return [clause.strip() for clause in text.split('\n') if clause.strip()]

@st.cache_resource
def load_ner_pipeline():
    return pipeline("ner", grouped_entities=True, model="dslim/bert-base-NER")

def extract_entities(text: str, ner_pipe) -> List[Dict]:
    return ner_pipe(text)

st.title("ClauseWise: Legal Document Analyzer")

uploaded_file = st.file_uploader("Upload a legal document (PDF, DOCX, TXT)", type=["pdf", "docx", "txt"])

if uploaded_file:
    filetype = uploaded_file.name.split('.')[-1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{filetype}") as tmp_file:
        tmp_file.write(uploaded_file.read())
        tmp_file.flush()
        tmp_file.seek(0)
        text = extract_text(tmp_file.name, filetype)
    os.unlink(tmp_file.name)

    st.subheader("Document Type Classification")
    doc_type = granite_classify_document(text)
    st.write(f"**Detected Document Type:** {doc_type}")

    st.subheader("Clause Extraction and Breakdown")
    clauses = split_into_clauses(text)
    for idx, clause in enumerate(clauses, 1):
        st.markdown(f"**Clause {idx}:** {clause}")

    st.subheader("Clause Simplification")
    for idx, clause in enumerate(clauses, 1):
        simplified = granite_simplify_clause(clause)
        st.markdown(f"**Simplified Clause {idx}:** {simplified}")

    st.subheader("Named Entity Recognition (NER)")
    ner_pipe = load_ner_pipeline()
    entities = extract_entities(text, ner_pipe)
    st.json(entities)
else:
    st.info("Please upload a legal document to begin analysis.")