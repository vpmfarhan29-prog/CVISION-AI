
import spacy
import re

nlp = spacy.load("en_core_web_sm")

SKILLS_DATABASE = [
    "python", "java", "c", "c++", "html", "css", "javascript",
    "sql", "sqlite", "mysql", "mongodb", "machine learning",
    "deep learning", "artificial intelligence", "data science",
    "data analysis", "pandas", "numpy", "scikit-learn",
    "tensorflow", "pytorch", "spacy", "nlp",
    "streamlit", "flask", "django", "fastapi",
    "git", "github", "excel", "power bi", "tableau",
    "communication", "problem solving"
]


def extract_skills(text):
    text_lower = text.lower()
    found_skills = []

    for skill in SKILLS_DATABASE:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text_lower):
            found_skills.append(skill)

    return found_skills


def extract_education(text):
    doc = nlp(text)

    education_keywords = [
        "bachelor", "master", "degree", "b.e",
        "b.tech", "b.sc", "m.tech", "phd",
        "diploma", "computer science"
    ]

    found = []

    for keyword in education_keywords:
        if keyword in text.lower():
            found.append(keyword)

    return ", ".join(found) if found else "Not specified"


def extract_experience(text):
    matches = re.findall(
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?",
        text.lower()
    )

    if matches:
        return max(float(x) for x in matches)

    return 0


def extract_entities(text):
    doc = nlp(text)

    entities = []

    for ent in doc.ents:
        entities.append({
            "text": ent.text,
            "label": ent.label_
        })

    return entities


def analyse_resume(text):
    doc = nlp(text)

    return {
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience": extract_experience(text),
        "entities": [
            {
                "text": ent.text,
                "label": ent.label_
            }
            for ent in doc.ents
        ]
    }
