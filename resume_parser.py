
import pdfplumber
from docx import Document
import re


def extract_pdf(file):
    text = ""

    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text


def extract_docx(file):
    document = Document(file)

    text = "\n".join(
        paragraph.text for paragraph in document.paragraphs
    )

    return text


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_resume(file):
    filename = file.name.lower()

    if filename.endswith(".pdf"):
        text = extract_pdf(file)

    elif filename.endswith(".docx"):
        text = extract_docx(file)

    else:
        raise ValueError("Only PDF and DOCX files are supported.")

    return {
        "original_text": text,
        "cleaned_text": clean_text(text)
    }
