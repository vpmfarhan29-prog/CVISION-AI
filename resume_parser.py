
import pdfplumber
from docx import Document
from PIL import Image
import pytesseract
import pandas as pd
import re

# Tesseract OCR installation path on Windows
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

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

    return "\n".join(
        paragraph.text for paragraph in document.paragraphs
    )

def extract_image(file):
    image = Image.open(file)

    text = pytesseract.image_to_string(image)

    return text

def extract_csv(file):
    dataframe = pd.read_csv(file)

    # Convert CSV rows and columns into readable text
    text = dataframe.fillna("").astype(str).to_string(
        index=False
    )

    return text

def clean_text(text):
    text = re.sub(r"\s+", " ", text)

    return text.strip()
def extract_image(file):
    file.seek(0)
    image = Image.open(file)
    return pytesseract.image_to_string(image)
def extract_csv(file):
    file.seek(0)
    dataframe = pd.read_csv(file)
    return dataframe.fillna("").astype(str).to_string(index=False)
def extract_resume(file):
    filename = file.name.lower()

    if filename.endswith(".pdf"):
        text = extract_pdf(file)

    elif filename.endswith(".docx"):
        text = extract_docx(file)

    elif filename.endswith((".png", ".jpg", ".jpeg")):
        text = extract_image(file)

    elif filename.endswith(".csv"):
        text = extract_csv(file)

    else:
        raise ValueError("Unsupported file format.")

    return {
        "original_text": text,
        "cleaned_text": clean_text(text)
    }

def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_resume(file):
    filename = file.name.lower()

    if filename.endswith(".pdf"):
        text = extract_pdf(file)

    elif filename.endswith(".docx"):
        text = extract_docx(file)

    elif filename.endswith((".png", ".jpg", ".jpeg")):
        text = extract_image(file)

    elif filename.endswith(".csv"):
        text = extract_csv(file)

    else:
        raise ValueError("Unsupported file format.")

    return {
        "original_text": text,
        "cleaned_text": clean_text(text)
    }