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
# 1A. PREMIUM MIDNIGHT BLUE DESIGN SYSTEM
# --------------------------------------------------
THEME = {
    "page": "#F3F6FC",
    "surface": "#FFFFFF",
    "ink": "#24324A",
    "muted": "#687790",
    "brand": "#4776D0",
    "brand2": "#6C9BFF",
    "sidebar1": "#17243B",
    "sidebar2": "#263B5B",
    "hero1": "#17243B",
    "hero2": "#263F68",
    "hero3": "#4776D0",
    "glow": "rgba(50, 91, 160, .16)",
    "metric": "#263F68",
}

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

    html, body, [class*="css"] {{ font-family: 'DM Sans', sans-serif; }}

    [data-testid="stAppViewContainer"] {{
        background: {THEME['page']};
        color: {THEME['ink']};
    }}

    [data-testid="stHeader"] {{ background: rgba(243,246,252,.92); }}
    .block-container {{ max-width: 1350px; padding-top: 2rem; padding-bottom: 4rem; }}

    /* Midnight Blue sidebar */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {THEME['sidebar1']} 0%, {THEME['sidebar2']} 100%);
        border-right: 1px solid rgba(255,255,255,.10);
    }}
    [data-testid="stSidebar"] * {{ color: #FFFFFF !important; }}
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{ color: #D5E0F3 !important; }}

    [data-testid="stSidebar"] [role="radiogroup"] label {{
        background: rgba(255,255,255,.07);
        border: 1px solid rgba(255,255,255,.07);
        border-radius: 12px;
        padding: 10px 13px;
        margin-bottom: 8px;
        transition: .2s ease;
    }}
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {{
        background: rgba(108,155,255,.20);
        border-color: rgba(108,155,255,.4);
    }}

    /* LOGOUT: white button with DARK NAVY text */
    [data-testid="stSidebar"] [data-testid="stButton"] button {{
        background: #FFFFFF !important;
        color: #17243B !important;
        border: 2px solid #FFFFFF !important;
        border-radius: 12px !important;
        font-weight: 800 !important;
        opacity: 1 !important;
        min-height: 46px;
    }}
    [data-testid="stSidebar"] [data-testid="stButton"] button *,
    [data-testid="stSidebar"] [data-testid="stButton"] button p,
    [data-testid="stSidebar"] [data-testid="stButton"] button span,
    [data-testid="stSidebar"] [data-testid="stButton"] button div {{
        color: #17243B !important;
        opacity: 1 !important;
        font-weight: 800 !important;
    }}
    [data-testid="stSidebar"] [data-testid="stButton"] button:hover {{
        background: #DCE8FF !important;
        border-color: #DCE8FF !important;
    }}

    /* Main hero */
    .career-hero, .resume-hero {{
        background: linear-gradient(115deg, #17243B 0%, #263F68 60%, #4776D0 115%);
        border-radius: 25px;
        padding: 38px 40px;
        color: #FFFFFF;
        margin-bottom: 28px;
        box-shadow: 0 15px 40px rgba(23,36,59,.16);
        position: relative;
        overflow: hidden;
    }}
    .career-hero h1, .resume-hero h1 {{
        color: #FFFFFF !important;
        font-family: 'Manrope', sans-serif;
        font-size: clamp(28px, 4vw, 43px);
        font-weight: 800;
        line-height: 1.15;
        margin: 15px 0 10px;
    }}
    .career-hero p, .resume-hero p {{
        color: #E0E9FA !important;
        font-size: 16px;
        max-width: 720px;
        line-height: 1.7;
    }}
    .hero-label, .hero-kicker {{
        display: inline-block;
        background: rgba(255,255,255,.13);
        border: 1px solid rgba(255,255,255,.25);
        color: #FFFFFF !important;
        padding: 7px 13px;
        border-radius: 30px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1px;
    }}
    .hero-points {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 20px; }}
    .hero-points span {{
        color: #FFFFFF !important;
        background: rgba(255,255,255,.13);
        border: 1px solid rgba(255,255,255,.2);
        border-radius: 999px;
        padding: 7px 11px;
        font-size: 12px;
        font-weight: 600;
    }}

    /* Cards and metrics */
    .feature-card {{
        background: #FFFFFF;
        border: 1px solid #E5EAF3;
        border-radius: 18px;
        padding: 22px;
        min-height: 155px;
        box-shadow: 0 5px 20px rgba(30,50,80,.045);
        margin-bottom: 15px;
    }}
    .feature-card h3 {{ color: #24324A !important; font-size: 18px; }}
    .feature-card p {{ color: #687790 !important; font-size: 14px; line-height: 1.6; }}
    [data-testid="stMetric"] {{
        background: #FFFFFF;
        border: 1px solid #E5EAF3;
        border-radius: 17px;
        padding: 18px;
        box-shadow: 0 5px 18px rgba(30,50,80,.04);
    }}
    [data-testid="stMetricLabel"] {{ color: #687790 !important; font-weight: 600; }}
    [data-testid="stMetricValue"] {{ color: #263F68 !important; font-weight: 800; }}

    /* Inputs, buttons and analysis widgets */
    [data-testid="stButton"] button,
    [data-testid="stDownloadButton"] button {{
        border-radius: 11px;
        min-height: 42px;
        font-weight: 700;
    }}
    [data-testid="stButton"] button[kind="primary"] {{
        background: linear-gradient(110deg, #315AA8, #6C9BFF);
        color: #FFFFFF !important;
        border: none;
    }}
    [data-testid="stButton"] button[kind="primary"] * {{ color: #FFFFFF !important; }}
    [data-testid="stFileUploader"] {{
        background: #FFFFFF;
        border: 1px dashed #9AB5E8;
        border-radius: 16px;
        padding: 15px;
    }}
    [data-testid="stExpander"] {{ background: #FFFFFF; border: 1px solid #E5EAF3; border-radius: 14px; }}
    [data-testid="stProgress"] > div > div {{
        background: linear-gradient(90deg, #315AA8, #6C9BFF);
        border-radius: 20px;
    }}
    [data-testid="stAlert"] {{ border-radius: 13px; }}
    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3,
    [data-testid="stAppViewContainer"] h4 {{ color: #24324A !important; }}
    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] label {{ color: #40506A; }}
    hr {{ border-color: #E2E8F2; }}

    @media (max-width: 700px) {{
        .block-container {{ padding: 1rem 1rem 3rem; }}
        .career-hero, .resume-hero {{ padding: 25px 22px; }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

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
# 3. NAVIGATION CALLBACKS AND SIDEBAR
# --------------------------------------------------
def change_page(page):
    st.session_state["active_page"] = page

if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Dashboard"

with st.sidebar:
    st.markdown("# 🚀 ResumeAI")
    st.caption("Your AI Career Studio")
    st.divider()
    st.markdown("### WORKSPACE")

    selected_page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Resume Analysis",
            "AI Career Ideas",
            "Options",
        ],
        key="active_page",
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("### ACCOUNT")
    st.caption("Currently signed in as")
    st.write(st.session_state["user"].get("email", "User"))
    st.write("")

    if st.button("🚪  Logout", key="sidebar_logout", use_container_width=True):
        logout_user()
        st.rerun()

    st.divider()
    st.caption("ResumeAI Career Studio")
    st.caption("Midnight Blue Edition")


# --------------------------------------------------
# 4. DASHBOARD PAGE
# --------------------------------------------------
def render_dashboard():
    st.markdown(
        """
        <section class="career-hero">
            <span class="hero-label">✦ YOUR PERSONAL AI CAREER STUDIO</span>
            <h1>Build your career.<br>Stand out with confidence.</h1>
            <p>
                Analyze your resume, discover suitable opportunities,
                strengthen your skills and prepare for interviews
                using your AI-powered career workspace.
            </p>
            <div class="hero-points">
                <span>✓ Resume insights</span>
                <span>✓ Job matching</span>
                <span>✓ AI career guidance</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Your Career Workspace")
    c1, c2, c3 = st.columns(3)
    c1.metric("Resume tools", "ATS + AI")
    c2.metric("Career support", "Skills + Jobs")
    c3.metric("Theme", "Midnight Blue")

    st.write("")
    st.subheader("What would you like to do today?")
    left, right = st.columns(2)

    with left:
        st.markdown(
            """
            <div class="feature-card">
                <h3>📄 Resume Analyzer</h3>
                <p>Upload a PDF, review your resume, check skill matches,
                and receive ATS improvement suggestions.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "Analyze My Resume →",
            key="dashboard_resume",
            type="primary",
            use_container_width=True,
            on_click=change_page,
            args=("Resume Analysis",),
        )

    with right:
        st.markdown(
            """
            <div class="feature-card">
                <h3>💡 AI Career Ideas</h3>
                <p>Explore portfolio projects, technical skills and
                practical placement preparation ideas.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "Explore Career Ideas →",
            key="dashboard_ideas",
            use_container_width=True,
            on_click=change_page,
            args=("AI Career Ideas",),
        )

    st.info(
        "Start by analyzing your latest resume. You can then generate an AI report "
        "and use the additional career tools already included in your project."
    )


# --------------------------------------------------
# 5. AI CAREER IDEAS PAGE
# --------------------------------------------------
def render_ai_ideas():
    st.title("💡 AI Career Ideas")
    st.write("Practical ideas to strengthen your technical profile and portfolio.")

    ideas = [
        (
            "AI Resume & Job Matching System",
            "Compare resumes with job descriptions, identify skill gaps and recommend suitable roles.",
        ),
        (
            "Full Stack Project",
            "Build a complete application with React, a backend API, database storage and deployment.",
        ),
        (
            "Student Performance Analysis",
            "Analyze student data and build visual reports or a prediction model.",
        ),
        (
            "RAG-Based Document Chatbot",
            "Create a chatbot that answers questions from uploaded documents using retrieval and a vector database.",
        ),
        (
            "AI Interview Preparation Tool",
            "Generate role-specific interview questions and evaluate written answers with feedback.",
        ),
    ]

    for title, description in ideas:
        with st.container(border=True):
            st.markdown(f"### {title}")
            st.write(description)

    st.divider()
    st.subheader("Placement Preparation Checklist")
    st.checkbox("Practise Java or Python fundamentals", key="career_check_fundamentals")
    st.checkbox("Solve DSA problems regularly", key="career_check_dsa")
    st.checkbox("Revise SQL and DBMS concepts", key="career_check_sql")
    st.checkbox("Publish projects with clear GitHub READMEs", key="career_check_github")
    st.checkbox("Prepare explanations of project architecture and decisions", key="career_check_projects")


# --------------------------------------------------
# 6. OPTIONS PAGE
# --------------------------------------------------
def render_options():
    st.title("⚙️ Options")
    st.write("Application and account information.")

    with st.container(border=True):
        st.subheader("Appearance")
        st.write("Current theme: **Midnight Blue**")
        st.caption("The theme is fixed. There is no colour selector in this version.")

    with st.container(border=True):
        st.subheader("Account")
        st.write("Signed-in email")
        st.info(st.session_state["user"].get("email", "Not available"))

    with st.container(border=True):
        st.subheader("About ResumeAI")
        st.write(
            "ResumeAI helps review resumes, estimate basic ATS compatibility, "
            "compare skills with job roles and generate AI-powered improvement suggestions."
        )


# --------------------------------------------------
# 4. RESUME ANALYSIS WORKSPACE
# --------------------------------------------------
def run_resume_analyzer():
    import re
    from pypdf import PdfReader
    from google import genai
    from enhancements import render_career_features

    st.markdown(
        """
        <section class="resume-hero">
          <span class="hero-kicker">✦ AI-powered career workspace</span>
          <h1>Turn your resume into your next opportunity.</h1>
          <p>Get a clear view of your ATS readiness, role-specific skill match, and practical improvements — all in one place.</p>
          <div class="hero-points">
            <span>✓ Resume insights</span><span>✓ Job skill matching</span><span>✓ AI improvement report</span>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("### Start with your resume")
    st.caption("Upload a text-based PDF to begin your personalized analysis.")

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
        type=["pdf"],
        key="resume_analysis_pdf_upload"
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

                    # ==========================================
                    # 17. CAREER GROWTH FEATURES
                    # ==========================================
                    render_career_features(
                        candidate_name=candidate_name,
                        email=email,
                        phone=phone,
                        degree=degree,
                        graduation_year=graduation_year,
                        found_skills=found_skills,
                        job_role=job_role,
                        job_requirements=job_requirements,
                        matched_skills=matched_skills,
                        missing_skills=missing_skills,
                        match_percentage=match_percentage,
                        resume_text=resume_text
                    )

        except Exception as e:

            st.error(f"Error processing resume: {e}")

    else:

        st.info("Please upload your PDF resume to begin.")


# --------------------------------------------------
# 7. APPLICATION PAGE ROUTER
# --------------------------------------------------
if selected_page == "Dashboard":
    render_dashboard()
elif selected_page == "Resume Analysis":
    run_resume_analyzer()
elif selected_page == "AI Career Ideas":
    render_ai_ideas()
elif selected_page == "Options":
    render_options()
