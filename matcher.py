
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")


def calculate_similarity(resume_text, job_description):
    embeddings = model.encode([
        resume_text,
        job_description
    ])

    score = cosine_similarity(
        [embeddings[0]],
        [embeddings[1]]
    )[0][0]

    return float(score * 100)


def match_candidate(
    resume_text,
    resume_skills,
    resume_experience,
    resume_education,
    job_description,
    required_skills,
    required_experience,
    required_education
):
    matched_skills = [
        skill for skill in required_skills
        if skill.lower() in [s.lower() for s in resume_skills]
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill.lower() not in [s.lower() for s in resume_skills]
    ]

    if required_skills:
        skill_score = (
            len(matched_skills) / len(required_skills)
        ) * 100
    else:
        skill_score = 100

    semantic_score = calculate_similarity(
        resume_text,
        job_description
    )

    if required_experience <= 0:
        experience_score = 100
    else:
        experience_score = min(
            resume_experience / required_experience * 100,
            100
        )

    if not required_education or required_education.lower() == "none":
        education_score = 100
    elif required_education.lower() in resume_education.lower():
        education_score = 100
    else:
        education_score = 0

    final_score = (
        skill_score * 0.50 +
        semantic_score * 0.30 +
        experience_score * 0.10 +
        education_score * 0.10
    )

    return {
        "final_score": round(final_score, 2),
        "skill_score": round(skill_score, 2),
        "semantic_score": round(semantic_score, 2),
        "experience_score": round(experience_score, 2),
        "education_score": round(education_score, 2),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }
