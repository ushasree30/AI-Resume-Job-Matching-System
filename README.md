# 🤖 AI Resume and Job Matching System

An AI-powered resume analysis application that helps job seekers evaluate their resumes, identify skill gaps, and receive personalized improvement suggestions using Google Gemini AI.

## 🚀 Features

- **PDF Resume Upload:** Upload your resume in PDF format.
- **Resume Information Extraction:** Extract candidate details, education, contact information, and technical skills.
- **Job Role Matching:** Compare resume skills against selected job roles.
- **Job Match Score:** View matched and missing skills.
- **AI Resume Improvement:** Generate personalized resume feedback using Google Gemini AI.
- **Professional Summary Enhancement:** Get role-specific professional summary recommendations.
- **ATS Analysis:** Review keyword coverage, resume sections, and readability indicators.
- **Improvement Suggestions:** Receive actionable recommendations for improving your resume.
- **Downloadable Reports:** Download generated resume analysis and improvement reports.

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini API
- PyPDF
- Regular Expressions
- Python-dotenv

## 📂 Project Structure

```text
AI_Resume_Job_Matching/
│
├── app.py
├── job_matcher.py
├── resume_parser.py
├── test_gemini.py
├── requirements.txt
├── .gitignore
├── README.md
└── .env
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI_Resume_Job_Matching
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Gemini API

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

**Important:** Never upload your `.env` file or API key to GitHub.

### 6. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 🧠 How It Works

1. Upload a PDF resume.
2. Select your target job role.
3. Analyze the resume.
4. Review extracted details and job matching results.
5. Generate an AI-powered resume improvement report.
6. Review recommendations and download the report.

## 🎯 Project Objective

To help students and job seekers improve their resumes through automated resume parsing, job-specific skill matching, ATS-oriented checks, and AI-powered recommendations.

## ⚠️ Disclaimer

ATS scores and resume evaluations are educational estimates. They do not represent the actual scoring systems of specific companies or recruitment platforms. Always verify AI-generated recommendations before using them.



## 👩‍💻 Author

**Ushasree**

B.Tech Computer Science and Engineering Student

Developed the AI Resume & Job Matching System using Python, Streamlit, Google Gemini AI, and Supabase.

GitHub: [@ushasree30](https://github.com/ushasree30)
