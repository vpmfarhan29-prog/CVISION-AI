
import pandas as pd


def extract_csv_candidates(file):

    # Read CSV file
    file.seek(0)
    dataframe = pd.read_csv(file)

    # Remove empty rows
    dataframe = dataframe.fillna("")

    candidates = []

    # Process every row separately
    for _, row in dataframe.iterrows():

        candidate = {
            "name": str(row.get("name", "Unknown Candidate")).strip(),

            "email": str(row.get("email", "")).strip(),

            "education": str(row.get("education", "Not specified")).strip(),

            "skills": [
                skill.strip()
                for skill in str(row.get("skills", "")).split(",")
                if skill.strip()
            ],

            "experience": float(
                row.get("experience_years", 0) or 0
            ),

            "projects": str(row.get("projects", "")).strip(),

            "certifications": str(
                row.get("certifications", "")
            ).strip(),

            "resume_text": str(
                row.get("resume_text", "")
            ).strip()
        }

        # Build resume text if it is missing
        if not candidate["resume_text"]:

            candidate["resume_text"] = (
                f"Name: {candidate['name']}. "
                f"Education: {candidate['education']}. "
                f"Skills: {', '.join(candidate['skills'])}. "
                f"Experience: {candidate['experience']} years. "
                f"Projects: {candidate['projects']}. "
                f"Certifications: {candidate['certifications']}."
            )

        candidates.append(candidate)

    return candidates
