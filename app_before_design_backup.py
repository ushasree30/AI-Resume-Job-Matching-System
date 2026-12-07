import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from auth import get_supabase_client, logout_user
from auth_ui import show_auth_page

# --------------------------------------------------
# 1. APPLICATION CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="ResumeAI | Resume & Job Matcher",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load credentials from the .env file beside this app.py.
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)

# --------------------------------------------------
# 2. AUTHENTICATION GATE
# --------------------------------------------------
if "user" not in st.session_state:
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(135deg, #f4f7ff 0%, #eef2ff 55%, #f8fafc 100%);
        }
        [data-testid="stHeader"] { background: transparent; }
        .block-container { padding-top: 2rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    show_auth_page()
    st.stop()

# --------------------------------------------------
# 3. SIGNED-IN USER SIDEBAR
# --------------------------------------------------
with st.sidebar:
    st.markdown("# ResumeAI")
    st.caption("AI-powered career companion")
    st.divider()
    st.write("Signed in as")
    st.write(f"**{st.session_state['user'].get('email', 'User')}**")
    if st.button("Log out", use_container_width=True):
        logout_user()
        st.rerun()
    st.divider()
    st.caption("Your resume analysis workspace")

# --------------------------------------------------
# 4. RESUME ANALYSIS WORKSPACE
# --------------------------------------------------
def run_resume_analyzer():
    import re
    from pypdf import PdfReader
    from google import genai

    st.title("AI Resume and Job Matching System")
    st.write("Upload your resume to find suitable job opportunities.")

    # ==========================================
    # 2. JOB REQUIREMENTS
    # ==========================================

    job_requirements = {
        "Python Developer": ["Python", "SQL", "MySQL"],
        "Java Developer": ["Java", "Spring Boot", "SQL", "MySQL"],
        "Full Stack Developer": ["HTML", "CSS", "JavaScript", "React", "SQL"],
        "Data Analyst": ["Python", "SQL", "Machine Learning"],
        "Machine Learning Engineer": ["Python", "Machine Learning", "Deep Learning"],
        "Frontend Developer": ["HTML", "CSS", "JavaScript", "React"],
        "Backend Developer": ["Python", "Java", "SQL", "MySQL"]
    }

    # ==========================================
    # 3. RESUME UPLOAD
    # ==========================================

    uploaded_file = st.file_uploader(
        "Upload Your Resume",
        type=["pdf"]
    )

    # ==========================================
    # 4. PROCESS RESUME
    # ==========================================

    if uploaded_file is not None:

        st.success("Resume uploaded successfully!")

        try:

            reader = PdfReader(uploaded_file)
            resume_text = ""

            for page in reader.pages:
                resume_text += page.extract_text() or ""

            if not resume_text.strip():

                st.warning("No readable text found in this PDF.")

            else:

                # ==========================================
                # 5. JOB ROLE SELECTION
                # ==========================================

                st.divider()
                st.subheader("Select Your Target Job Role")

                job_role = st.selectbox(
                    "Choose a job role",
                    list(job_requirements.keys())
                )

                # ==========================================
                # 6. ANALYZE RESUME
                # ==========================================

                if st.button("Analyze Resume", type="primary"):
                    st.session_state["resume_analyzed"] = True
                    st.session_state["analysis_save_attempted"] = False
                    st.session_state.pop("saved_analysis_id", None)
                    st.session_state.pop("ai_report", None)

                if st.session_state.get("resume_analyzed", False):

                    st.divider()

                    # ==========================================
                    # 7. CANDIDATE INFORMATION
                    # ==========================================

                    st.subheader("Candidate Information")

                    lines = [
                        line.strip()
                        for line in resume_text.splitlines()
                        if line.strip()
                    ]

                    candidate_name = "Not Found"

                    if lines:
                        candidate_name = re.split(
                            r'[\+\d|]',
                            lines[0]
                        )[0].strip()

                        if not candidate_name:
                            candidate_name = "Not Found"

                    email_match = re.search(
                        r'[\w.+-]+@[\w-]+\.[\w.-]+',
                        resume_text
                    )

                    email = (
                        email_match.group(0)
                        if email_match else "Not Found"
                    )

                    phone_match = re.search(
                        r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)',
                        resume_text
                    )

                    phone = (
                        phone_match.group(0)
                        if phone_match else "Not Found"
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        st.write("**Candidate Name:**", candidate_name)
                        st.write("**Email Address:**", email)

                    with col2:
                        st.write("**Phone Number:**", phone)

                    # ==========================================
                    # 8. EDUCATION DETAILS
                    # ==========================================

                    st.divider()
                    st.subheader("Education Details")

                    degree_pattern = (
                        r'\b(Bachelor\s+of\s+Technology|'
                        r'Bachelor\s+of\s+Engineering|'
                        r'B\s*\.?\s*Tech|'
                        r'B\s*\.?\s*E\.?|'
                        r'B\s*\.?\s*Sc|'
                        r'M\s*\.?\s*Tech|'
                        r'M\s*\.?\s*Sc|'
                        r'MBA|MCA|BCA)\b'
                    )

                    degree_match = re.search(
                        degree_pattern,
                        resume_text,
                        re.IGNORECASE
                    )

                    degree = (
                        degree_match.group(0)
                        if degree_match else "Not Found"
                    )

                    year_match = re.search(
                        r'\b(20[2-3][0-9])\b',
                        resume_text
                    )

                    graduation_year = (
                        year_match.group(0)
                        if year_match else "Not Found"
                    )

                    cgpa_match = re.search(
                        r'\bCGPA\s*[:\-]?\s*(\d+(?:\.\d+)?)',
                        resume_text,
                        re.IGNORECASE
                    )

                    cgpa = (
                        cgpa_match.group(1)
                        if cgpa_match else "Not Found"
                    )

                    percentage_match = re.search(
                        r'\b(?:Percentage|Percent)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*%?',
                        resume_text,
                        re.IGNORECASE
                    )

                    percentage = (
                        percentage_match.group(1)
                        if percentage_match else "Not Found"
                    )

                    edu_col1, edu_col2 = st.columns(2)

                    with edu_col1:
                        st.write("**Degree:**", degree)
                        st.write("**Graduation Year:**", graduation_year)

                    with edu_col2:
                        st.write("**CGPA:**", cgpa)
                        st.write("**Percentage:**", percentage)

                    # ==========================================
                    # 9. EXTRACTED RESUME TEXT
                    # ==========================================

                    with st.expander("View Extracted Resume Text"):

                        st.text_area(
                            "Resume Content",
                            resume_text,
                            height=250
                        )

                    # ==========================================
                    # 10. SKILLS DETECTION
                    # ==========================================

                    skills = [
                        "Python",
                        "Java",
                        "C++",
                        "C",
                        "HTML",
                        "CSS",
                        "JavaScript",
                        "React",
                        "SQL",
                        "MySQL",
                        "Spring Boot",
                        "Machine Learning",
                        "Deep Learning",
                        "AWS"
                    ]

                    found_skills = []

                    for skill in skills:

                        if skill == "C":
                            pattern = r'(?<![A-Za-z0-9+#])C(?![A-Za-z0-9+#])'
                        else:
                            pattern = (
                                rf"(?<![A-Za-z0-9])"
                                rf"{re.escape(skill)}"
                                rf"(?![A-Za-z0-9])"
                            )

                        if re.search(
                            pattern,
                            resume_text,
                            re.IGNORECASE
                        ):
                            found_skills.append(skill)

                    st.divider()
                    st.subheader("Detected Skills")

                    if found_skills:

                        skill_columns = st.columns(3)

                        for index, skill in enumerate(found_skills):
                            with skill_columns[index % 3]:
                                st.success(f"✓ {skill}")

                    else:
                        st.warning(
                            "No supported skills detected in this resume."
                        )

                    # ==========================================
                    # 11. JOB MATCHING
                    # ==========================================

                    required_skills = job_requirements[job_role]

                    detected_lower = [
                        skill.lower()
                        for skill in found_skills
                    ]

                    matched_skills = [
                        skill
                        for skill in required_skills
                        if skill.lower() in detected_lower
                    ]

                    missing_skills = [
                        skill
                        for skill in required_skills
                        if skill.lower() not in detected_lower
                    ]

                    match_percentage = (
                        len(matched_skills) /
                        len(required_skills)
                    ) * 100

                    # ==========================================
                    # 12. JOB MATCH RESULTS
                    # ==========================================

                    st.divider()
                    st.subheader("Job Match Results")

                    st.metric(
                        "Resume Match Score",
                        f"{match_percentage:.2f}%"
                    )

                    st.progress(match_percentage / 100)

                    st.write("**Selected Job Role:**", job_role)

                    match_col, missing_col = st.columns(2)

                    with match_col:

                        st.markdown("### Matched Skills")

                        if matched_skills:

                            for skill in matched_skills:
                                st.success(f"✓ {skill}")

                        else:
                            st.info("No matching skills found.")

                    with missing_col:

                        st.markdown("### Missing Skills")

                        if missing_skills:

                            for skill in missing_skills:
                                st.warning(f"✗ {skill}")

                        else:
                            st.success("No missing skills!")

                    st.caption(
                        "This score measures the percentage of listed "
                        "job requirements detected in your resume. "
                        "It is not a complete measure of employability."
                    )

                    # ==========================================
                    # 13. SKILL RECOMMENDATIONS
                    # ==========================================

                    st.divider()
                    st.subheader("Skill Improvement Recommendations")

                    if missing_skills:

                        st.write(
                            "Consider learning these skills "
                            "to improve your job readiness:"
                        )

                        for skill in missing_skills:
                            st.write(f"📚 {skill}")

                    else:

                        st.success(
                            "You have all the required skills "
                            "in our current matching list!"
                        )

                    # ==========================================
                    # 14. ATS SCORE ANALYSIS
                    # ==========================================

                    st.divider()
                    st.header("📊 ATS Resume Score Analysis")

                    st.write(
                        "Check your resume's basic ATS compatibility, "
                        "keyword coverage and section completeness."
                    )

                    # Contact information: 15 points
                    contact_score = 0

                    if email != "Not Found":
                        contact_score += 8

                    if phone != "Not Found":
                        contact_score += 7

                    # Resume sections: 25 points
                    section_checks = {
                        "Professional Summary": [
                            r'professional summary',
                            r'career objective',
                            r'profile summary',
                            r'objective'
                        ],
                        "Education": [
                            r'education',
                            r'academic qualification'
                        ],
                        "Technical Skills": [
                            r'technical skills',
                            r'technologies',
                            r'skills'
                        ],
                        "Projects": [
                            r'projects',
                            r'academic projects',
                            r'personal projects'
                        ],
                        "Experience / Internship": [
                            r'experience',
                            r'internship',
                            r'work history'
                        ]
                    }

                    section_score = 0
                    section_results = {}

                    for section, patterns in section_checks.items():

                        found = any(
                            re.search(
                                pattern,
                                resume_text,
                                re.IGNORECASE
                            )
                            for pattern in patterns
                        )

                        section_results[section] = found

                        if found:
                            section_score += 5

                    # Job keyword coverage: 25 points
                    keyword_score = round(
                        (len(matched_skills) / len(required_skills)) * 25
                    )

                    # Education: 10 points
                    education_score = 0

                    if degree != "Not Found":
                        education_score += 4

                    if graduation_year != "Not Found":
                        education_score += 2

                    if cgpa != "Not Found" or percentage != "Not Found":
                        education_score += 4

                    # Projects and experience: 15 points
                    project_experience_score = 0

                    if re.search(
                        r'\b(project|projects)\b',
                        resume_text,
                        re.IGNORECASE
                    ):
                        project_experience_score += 8

                    if re.search(
                        r'\b(internship|experience|employment|work experience)\b',
                        resume_text,
                        re.IGNORECASE
                    ):
                        project_experience_score += 7

                    # Basic text readability and formatting: 10 points
                    formatting_score = 0

                    if len(resume_text.strip()) >= 300:
                        formatting_score += 4

                    if len(lines) >= 8:
                        formatting_score += 3

                    if len(resume_text) > 0:
                        unusual_character_ratio = (
                            len(re.findall(r'[^\x09\x0A\x0D\x20-\x7E]', resume_text))
                            / len(resume_text)
                        )

                        if unusual_character_ratio < 0.10:
                            formatting_score += 3

                    ats_score = (
                        contact_score
                        + section_score
                        + keyword_score
                        + education_score
                        + project_experience_score
                        + formatting_score
                    )

                    ats_score = min(ats_score, 100)

                    # Display score
                    ats_col1, ats_col2 = st.columns(2)

                    with ats_col1:
                        st.metric(
                            "Estimated ATS Compatibility Score",
                            f"{ats_score}/100"
                        )

                    with ats_col2:
                        if ats_score >= 80:
                            st.success("Strong basic ATS compatibility")
                        elif ats_score >= 60:
                            st.info("Moderate ATS compatibility")
                        else:
                            st.warning("Resume needs improvement")

                    st.progress(ats_score / 100)

                    # Score breakdown
                    st.subheader("ATS Score Breakdown")

                    score_breakdown = {
                        "Contact Information": (contact_score, 15),
                        "Resume Sections": (section_score, 25),
                        "Job Keyword Coverage": (keyword_score, 25),
                        "Education Details": (education_score, 10),
                        "Projects and Experience": (project_experience_score, 15),
                        "Text Readability": (formatting_score, 10)
                    }

                    for category, (earned, maximum) in score_breakdown.items():

                        st.write(
                            f"**{category}:** {earned}/{maximum}"
                        )

                        st.progress(earned / maximum)

                    # Section completeness
                    st.subheader("Resume Section Completeness")

                    section_col1, section_col2 = st.columns(2)

                    for index, (section, found) in enumerate(
                        section_results.items()
                    ):

                        with (
                            section_col1
                            if index % 2 == 0
                            else section_col2
                        ):

                            if found:
                                st.success(f"✓ {section} found")
                            else:
                                st.warning(f"✗ {section} missing")

                    # ATS recommendations
                    st.subheader("ATS Improvement Suggestions")

                    ats_suggestions = []

                    if email == "Not Found":
                        ats_suggestions.append(
                            "Add a professional email address."
                        )

                    if phone == "Not Found":
                        ats_suggestions.append(
                            "Add a valid contact phone number."
                        )

                    for section, found in section_results.items():

                        if not found:
                            ats_suggestions.append(
                                f"Add a clearly labelled {section} section."
                            )

                    if missing_skills:
                        ats_suggestions.append(
                            "Include relevant job keywords where they "
                            "accurately reflect your real skills: "
                            + ", ".join(missing_skills)
                        )

                    if degree == "Not Found":
                        ats_suggestions.append(
                            "Clearly mention your degree and specialization."
                        )

                    if project_experience_score < 15:
                        ats_suggestions.append(
                            "Add detailed academic projects, internships "
                            "or relevant work experience."
                        )

                    if formatting_score < 10:
                        ats_suggestions.append(
                            "Use clear headings, readable text and a "
                            "simple single-column resume layout."
                        )

                    if ats_suggestions:

                        for suggestion in ats_suggestions:
                            st.write(f"💡 {suggestion}")

                    else:
                        st.success(
                            "All checks in this basic ATS assessment passed."
                        )

                    st.caption(
                        "Important: This is an educational, rule-based estimate. "
                        "It does not reproduce the scoring system of any "
                        "specific employer or ATS platform. PDF text extraction "
                        "cannot reliably inspect visual layout, columns, fonts "
                        "or all tables."
                    )

                    # ==========================================
                    # 15. SAVE ANALYSIS TO SUPABASE
                    # ==========================================

                    if not st.session_state.get("analysis_save_attempted", False):
                        try:
                            supabase = get_supabase_client()

                            analysis_payload = {
                                "resume_filename": uploaded_file.name,
                                "candidate_name": candidate_name,
                                "target_role": job_role,
                                "ats_score": int(ats_score),
                                "match_score": int(round(match_percentage)),
                                "analysis_data": {
                                    "detected_skills": found_skills,
                                    "matched_skills": matched_skills,
                                    "missing_skills": missing_skills,
                                    "degree": degree,
                                    "graduation_year": graduation_year,
                                    "cgpa": cgpa,
                                    "percentage": percentage,
                                    "section_results": section_results,
                                    "score_breakdown": {
                                        category: {
                                            "earned": int(earned),
                                            "maximum": int(maximum),
                                        }
                                        for category, (earned, maximum) in score_breakdown.items()
                                    },
                                    "ats_suggestions": ats_suggestions,
                                },
                                "ai_report": "",
                            }

                            save_response = (
                                supabase.table("resume_analyses")
                                .insert(analysis_payload)
                                .execute()
                            )

                            saved_rows = getattr(save_response, "data", None) or []
                            if not saved_rows or not saved_rows[0].get("id"):
                                raise RuntimeError(
                                    "Supabase did not return the saved analysis ID."
                                )

                            st.session_state["saved_analysis_id"] = saved_rows[0]["id"]
                            st.session_state["analysis_saved"] = True
                            st.success("Your resume analysis was saved to your account.")

                        except Exception as save_error:
                            st.session_state["analysis_saved"] = False
                            st.warning(
                                "Your resume analysis is complete, but it could not "
                                "be saved to your history. You can still view and "
                                "download the results. Check your login session and "
                                "Supabase table permissions."
                            )
                            with st.expander("Database save details"):
                                st.code(
                                    f"{type(save_error).__name__}: {save_error}"
                                )
                        finally:
                            st.session_state["analysis_save_attempted"] = True

                    # ==========================================
                    # 16. GEMINI AI RESUME IMPROVEMENT
                    # ==========================================

                    st.divider()
                    st.header("🤖 AI Resume Improvement Report")

                    st.write(
                        "Get personalized resume feedback and "
                        "placement preparation suggestions using Google Gemini AI."
                    )

                    if st.button(
                        "Generate AI Resume Improvement Report",
                        type="primary"
                    ):

                        api_key = os.getenv(
                            "GEMINI_API_KEY", ""
                        ).strip()

                        if not api_key:

                            st.error(
                                "Gemini API key not found. "
                                "Please check your .env file."
                            )

                        else:

                            try:

                                with st.spinner(
                                    "Gemini AI is analyzing your resume. Please wait..."
                                ):

                                    client = genai.Client(
                                        api_key=api_key
                                    )

                                    prompt = f"""
    You are an expert resume reviewer and campus placement mentor.

    Analyze this student's resume for the target job role:
    {job_role}

    RESUME TEXT:
    {resume_text[:18000]}

    DETECTED SKILLS:
    {', '.join(found_skills)}

    MATCHED SKILLS:
    {', '.join(matched_skills)}

    MISSING SKILLS:
    {', '.join(missing_skills)}

    RULE-BASED JOB MATCH SCORE:
    {match_percentage:.2f}%

    ESTIMATED ATS SCORE:
    {ats_score}/100

    Provide a detailed and practical improvement report.

    Use these sections:

    1. PROFESSIONAL SUMMARY IMPROVEMENT
    Suggest a stronger professional summary based only on actual
    experience and skills. Do not invent experience.

    2. RESUME STRENGTHS
    Identify the strongest parts of this resume.

    3. AREAS TO IMPROVE
    Identify weak or missing sections.

    4. TECHNICAL SKILL RECOMMENDATIONS
    Recommend skills relevant to the selected role.

    5. PROJECT DESCRIPTION IMPROVEMENTS
    Suggest ways to improve project descriptions without inventing projects.

    6. PLACEMENT PREPARATION
    Suggest technical and interview preparation topics.

    7. ATS IMPROVEMENT
    Suggest ways to improve keyword usage and resume structure.

    8. ACTION PLAN
    Provide five prioritized actions.

    Be encouraging, realistic and specific.
    Do not invent certifications, marks, experience or achievements.
    """

                                    response = client.models.generate_content(
                                        model="gemini-3.5-flash-lite",
                                        contents=prompt
                                    )

                                    st.session_state["ai_report"] = (
                                        response.text or
                                        "Gemini returned an empty response."
                                    )

                                    saved_analysis_id = st.session_state.get(
                                        "saved_analysis_id"
                                    )
                                    if saved_analysis_id:
                                        try:
                                            supabase = get_supabase_client()
                                            (
                                                supabase.table("resume_analyses")
                                                .update({"ai_report": st.session_state["ai_report"]})
                                                .eq("id", saved_analysis_id)
                                                .execute()
                                            )
                                            st.session_state["ai_report_saved"] = True
                                        except Exception as report_save_error:
                                            st.session_state["ai_report_saved"] = False
                                            st.warning(
                                                "The AI report was generated, but it could not "
                                                "be attached to your saved history record."
                                            )
                                            with st.expander("AI report save details"):
                                                st.code(
                                                    f"{type(report_save_error).__name__}: "
                                                    f"{report_save_error}"
                                                )

                            except Exception as error:

                                st.error(
                                    f"Gemini AI error: {error}"
                                )

                    # Display generated report
                    if st.session_state.get("ai_report"):

                        st.success(
                            "Your AI Resume Improvement Report is ready!"
                        )

                        st.markdown(
                            st.session_state["ai_report"]
                        )

                        st.download_button(
                            label="Download AI Improvement Report",
                            data=st.session_state["ai_report"],
                            file_name="AI_Resume_Improvement_Report.txt",
                            mime="text/plain"
                        )

        except Exception as e:

            st.error(f"Error processing resume: {e}")

    else:

        st.info("Please upload your PDF resume to begin.")


run_resume_analyzer()
