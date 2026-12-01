
import streamlit as st
import pandas as pd
import os
import re

from csv_parser import extract_csv_candidates
from database import (
    create_tables,
    save_candidate,
    save_screening_result,
    get_dashboard_data
)

from resume_parser import extract_resume
from nlp_engine import analyse_resume
from matcher import match_candidate

st.set_page_config(
    page_title="CVISION AI - Resume Shortlisting",
    page_icon="",
    layout="wide"
)

UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

create_tables()

st.title("CVISION AI")

st.subheader("AI-Powered Resume Shortlisting System")

st.markdown("""
Upload candidate resumes and let TalentAI analyse and rank
candidates based on their skills, experience, education,
and semantic similarity.
""")
# Sidebar Navigation

st.sidebar.title("CVISION AI Navigation")

page = st.sidebar.radio(
    "Choose a page",
    ["Dashboard", "New Screening", "About"]
)
# New Screening Page

if page == "New Screening":

    st.header("📄 New Resume Screening")

    st.write("Enter the job requirements below.")
        # Job Details

    job_title = st.text_input(
        "Job Title",
        placeholder="Example: Python Developer"
    )

    job_description = st.text_area(
        "Job Description",
        height=180,
        placeholder="Enter the complete job description..."
    )

    required_skills_text = st.text_input(
        "Required Skills",
        placeholder="Python, Java, SQL, Machine Learning"
    )

    required_experience = st.number_input(
        "Required Experience (Years)",
        min_value=0.0,
        max_value=50.0,
        value=0.0,
        step=0.5
    )

    required_education = st.selectbox(
        "Required Education",
        [
            "None",
            "Bachelor",
            "Master",
            "B.E",
            "B.Tech",
            "Computer Science",
            "Diploma"
        ]
    )
        # Resume Upload Section

    st.divider()

    st.subheader("📂 Upload Candidate Resumes")

    uploaded_files = st.file_uploader(
        "Upload PDF or DOCX resumes",
        type=["pdf", "docx", "png", "jpg", "jpeg", "csv"],
        accept_multiple_files=True
    )

    st.caption("You can upload multiple resumes at once.")
        # Start AI Screening Button

    if st.button("Start AI Screening", type="primary"):

        if not job_title.strip():
            st.error("Please enter a job title.")

        elif not job_description.strip():
            st.error("Please enter a job description.")

        elif not uploaded_files:
            st.error("Please upload at least one resume.")
        else:

            required_skills = [
                skill.strip().lower()
                for skill in required_skills_text.split(",")
                if skill.strip()
            ]

           

            results = []

            progress = st.progress(0)
            status = st.empty()

            for index, uploaded_file in enumerate(uploaded_files):

                try:
                    status.write(f"Analysing {uploaded_file.name}...")

                    # Check whether the uploaded file is CSV
                    if uploaded_file.name.lower().endswith(".csv"):

                        csv_candidates = extract_csv_candidates(uploaded_file)

                    else:
                        # Process a PDF, DOCX or image as one candidate
                        extracted = extract_resume(uploaded_file)
                        resume_text = extracted["cleaned_text"]

                        if not resume_text:
                            st.warning(
                                f"No readable text found in {uploaded_file.name}"
                            )
                            progress.progress((index + 1) / len(uploaded_files))
                            continue

                        profile = analyse_resume(resume_text)

                        csv_candidates = [{
                            "name": os.path.splitext(uploaded_file.name)[0],
                            "education": profile["education"],
                            "skills": profile["skills"],
                            "experience": profile["experience"],
                            "resume_text": resume_text
                        }]

                    # Process every candidate separately
                    for candidate_number, candidate in enumerate(csv_candidates, start=1):

                        resume_text = candidate["resume_text"]

                        if not resume_text:
                            st.warning(
                                f"Skipping {candidate['name']}: no readable resume text."
                            )
                            continue

                        profile = {
                            "skills": candidate["skills"],
                            "education": candidate["education"],
                            "experience": candidate["experience"]
                        }

                        candidate_filename = uploaded_file.name

                        if uploaded_file.name.lower().endswith(".csv"):
                            candidate_filename = (
                                f"{uploaded_file.name} - Row {candidate_number}"
                            )

                        candidate_profile = {
                            "name": candidate["name"],
                            "filename": candidate_filename,
                            "resume_text": resume_text,
                            "skills": profile["skills"],
                            "education": profile["education"],
                            "experience": profile["experience"]
                        }

                        candidate_id = save_candidate(candidate_profile)

                        match_result = match_candidate(
                            resume_text,
                            profile["skills"],
                            profile["experience"],
                            profile["education"],
                            job_description,
                            required_skills,
                            required_experience,
                            required_education
                        )

                        save_screening_result(
                            candidate_id,
                            job_title,
                            match_result
                        )

                        results.append({
                            "Candidate": candidate_profile["name"],
                            "Filename": candidate_filename,
                            "Candidate ID": candidate_id,
                            "Match Score": match_result["final_score"],
                            "Skills Score": match_result["skill_score"],
                            "Semantic Score": match_result["semantic_score"],
                            "Experience Score": match_result["experience_score"],
                            "Education Score": match_result["education_score"],
                            "Matched Skills": ", ".join(match_result["matched_skills"]),
                            "Missing Skills": ", ".join(match_result["missing_skills"]),
                            "Experience": profile["experience"],
                            "Education": profile["education"],
                            "Resume Skills": ", ".join(profile["skills"])
                        })

                        st.write(f"Processed: {candidate_profile['name']}")

                except Exception as error:
                    st.error(
                        f"Error processing {uploaded_file.name}: {error}"
                    )

                progress.progress((index + 1) / len(uploaded_files))

            status.empty()

            if results:

                results = sorted(
                    results,
                    key=lambda x: x["Match Score"],
                    reverse=True
                )

                st.session_state["screening_results"] = results
                st.session_state["current_job"] = job_title

                st.success("Resume screening completed!")



            else:
                st.warning("No resumes could be processed successfully.")

                # Display Screening Results

if "screening_results" in st.session_state:

    results = st.session_state["screening_results"]

    st.divider()

    st.header("🏆 Candidate Ranking")

    st.write(
        f"Job: {st.session_state['current_job']}"
    )

    dataframe = pd.DataFrame(results)

    display_columns = [
        "Candidate",
        "Match Score",
        "Skills Score",
        "Semantic Score",
        "Experience Score",
        "Education Score"
    ]

    st.dataframe(
        dataframe[display_columns],
        use_container_width=True,
        hide_index=True
    )

            # Detailed Candidate Information

    st.subheader("Candidate Details")

    for candidate in results:

        with st.expander(
            f"{candidate['Candidate']} - {candidate['Match Score']}% Match"
        ):

            st.write(
                f"**Experience:** {candidate['Experience']} years"
            )

            st.write(
                f"**Education:** {candidate['Education']}"
            )

            st.write(
                f"**Skills:** {candidate['Resume Skills']}"
            )

            st.write(
                f"**Matched Skills:** {candidate['Matched Skills']}"
            )

            st.write(
                f"**Missing Skills:** {candidate['Missing Skills']}"
            )

            st.write("**Score Breakdown**")

            st.progress(
                min(candidate["Match Score"] / 100, 1.0)
            )

            st.write(
                f"Final Match Score: {candidate['Match Score']}%"
            )
        # Download Screening Results

    st.divider()

    st.subheader("Download Results")

    csv_data = dataframe.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Screening Results (CSV)",
        data=csv_data,
        file_name="talentai_screening_results.csv",
        mime="text/csv"
    )

    # Dashboard Page


elif page == "Dashboard":

    st.header("CVISION AI Dashboard")
    st.write("Overview of AI-powered resume screening results.")

    # Get data from SQLite database
    dashboard_data = get_dashboard_data()

    if not dashboard_data:

        st.info(
            "No screening records found. "
            "Go to New Screening and upload resumes."
    )

    else:

        dashboard_df = pd.DataFrame(dashboard_data)

        # Calculate statistics
        total_candidates = dashboard_df["Candidate ID"].nunique()
        total_screenings = len(dashboard_df)
        total_jobs = dashboard_df["Job Title"].nunique()
        average_score = dashboard_df["Match Score"].mean()

        shortlisted = (
            dashboard_df["Match Score"] >= 70
        ).sum()

        # Overview cards
        st.subheader("Recruitment Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Candidates Screened", total_candidates)
        col2.metric("Total Screenings", total_screenings)
        col3.metric("Jobs Screened", total_jobs)
        col4.metric("Average Match Score", f"{average_score:.2f}%")

        st.divider()

        # Shortlisting overview
        st.subheader("Shortlisting Overview")

        col1, col2 = st.columns(2)

        col1.metric("Potential Shortlist (70%+)", int(shortlisted))

        col2.metric(
            "Below 70%",
            total_screenings - int(shortlisted)
        )

        st.caption(
            "70% is an illustrative screening threshold, "
            "not an automatic hiring or rejection decision."
        )

        st.divider()

        # Match score distribution
        st.subheader("📈 Match Score Distribution")

        def get_score_category(score):

            if score >= 80:
                return "High (80–100%)"

            elif score >= 60:
                return "Good (60–79%)"

            elif score >= 40:
                return "Moderate (40–59%)"

            else:
                return "Low (Below 40%)"

        chart_df = dashboard_df.copy()

        chart_df["Score Category"] = (
            chart_df["Match Score"].apply(get_score_category)
        )

        distribution = (
            chart_df["Score Category"]
            .value_counts()
            .reindex(
                [
                    "High (80–100%)",
                    "Good (60–79%)",
                    "Moderate (40–59%)",
                    "Low (Below 40%)"
                ],
                fill_value=0
            )
        )

        st.bar_chart(distribution)

        st.divider()

        # Candidate rankings
        st.subheader("🏆 Candidate Rankings")

        ranking_df = dashboard_df.sort_values(
            by="Match Score",
            ascending=False
        )

        st.dataframe(
            ranking_df[
                [
                    "Candidate",
                    "Job Title",
                    "Match Score",
                    "Matched Skills",
                    "Missing Skills"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Recent screening records
        st.subheader("📋 Recent Screening Records")

        recent_df = dashboard_df.head(10)

        st.dataframe(
            recent_df[
                [
                    "Candidate",
                    "Filename",
                    "Job Title",
                    "Match Score"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        # Download report
        csv_data = dashboard_df.to_csv(index=False)

        st.download_button(
            label="📥 Download Dashboard Report",
            data=csv_data,
            file_name="talentai_dashboard_report.csv",
            mime="text/csv"
        )

# About Page

elif page == "About":

    st.header("About TalentAI")

    st.write("""
    TalentAI is an AI-powered resume shortlisting system
    designed to assist recruiters in screening resumes.

    ### Technologies Used

    - Python
    - Streamlit
    - spaCy
    - Scikit-learn
    - Sentence Transformers
    - PDFPlumber
    - python-docx
    - SQLite

    ### Main Features

    - Multiple resume uploads
    - PDF and DOCX text extraction
    - NLP-based skill extraction
    - Semantic resume matching
    - Candidate ranking
    - Skill gap identification
    - SQLite database storage
    - CSV result export

    ### Project Objective

    To make the initial resume screening process faster
    and more structured while keeping final recruitment
    decisions with human reviewers.
    """)