import io
import os
import re
from xml.sax.saxutils import escape

import streamlit as st


# =========================================================
# GEMINI AI HELPER
# =========================================================

def _generate(prompt):
    from google import genai

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing from your .env file.")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = (response.text or "").strip()

    if not result:
        raise RuntimeError("Gemini returned an empty response.")

    return result


# =========================================================
# 1. SMART JOB RECOMMENDATIONS
# =========================================================

def render_smart_job_recommendations(found_skills, job_requirements, selected_role):
    st.header("🎯 Smart Job Recommendations")
    st.caption("Discover roles that match your detected resume skills.")

    skill_set = {skill.casefold() for skill in found_skills}
    ranked = []

    for role, required in job_requirements.items():
        matched = [s for s in required if s.casefold() in skill_set]
        missing = [s for s in required if s.casefold() not in skill_set]
        score = round(len(matched) / len(required) * 100) if required else 0
        ranked.append((role, score, matched, missing))

    ranked.sort(key=lambda item: (item[1], len(item[2])), reverse=True)

    columns = st.columns(3)

    for index, (role, score, matched, missing) in enumerate(ranked[:3]):
        with columns[index]:
            st.metric(role, f"{score}% match")
            st.progress(score / 100)
            st.write("**✅ Matched:** " + (", ".join(matched) or "None detected"))
            st.write("**📚 To develop:** " + (", ".join(missing) or "No gaps"))
            if role == selected_role:
                st.caption("⭐ Your selected target role")

    with st.expander("📋 View all role matches"):
        for role, score, matched, missing in ranked:
            st.write(f"**{role} — {score}%**")
            st.caption(
                f"Matched: {', '.join(matched) or 'None'} | "
                f"Missing: {', '.join(missing) or 'None'}"
            )


# =========================================================
# 2. INTERACTIVE AI INTERVIEW
# =========================================================

def render_interview_practice(
    candidate_name, target_role, found_skills, matched_skills, missing_skills
):
    st.header("🎤 AI Interview Preparation")
    st.caption("Your AI interviewer asks one question at a time and evaluates your answers.")

    history_key = "interactive_interview_history"
    active_key = "interactive_interview_active"
    question_key = "interactive_interview_question"
    count_key = "interactive_interview_count"
    complete_key = "interactive_interview_complete"
    final_key = "interactive_interview_final_feedback"
    total_questions = 8

    if st.button("🚀 Start AI Mock Interview", type="primary", key="start_interactive_interview"):
        for key in (history_key, active_key, question_key, count_key, complete_key, final_key):
            st.session_state.pop(key, None)

        prompt = f"""
You are a professional technical interviewer.
Candidate: {candidate_name}
Target role: {target_role}
Resume skills: {', '.join(found_skills)}
Matched skills: {', '.join(matched_skills)}
Skills to improve: {', '.join(missing_skills)}

Greet the candidate and ask exactly ONE suitable first question.
Do not provide an answer or list other questions.
"""
        try:
            with st.spinner("Preparing your first interview question..."):
                first_question = _generate(prompt)

            st.session_state[history_key] = []
            st.session_state[active_key] = True
            st.session_state[question_key] = first_question
            st.session_state[count_key] = 1
            st.session_state[complete_key] = False
            st.rerun()
        except Exception as exc:
            st.error(f"Could not start the interview: {exc}")

    if st.session_state.get(active_key, False):
        history = st.session_state.get(history_key, [])
        question_number = st.session_state.get(count_key, 1)
        current_question = st.session_state.get(question_key, "")

        st.divider()
        st.subheader("💬 Live AI Interview")
        st.progress(min((question_number - 1) / total_questions, 1.0))
        st.caption(f"Question {question_number} of {total_questions}")

        for item in history:
            with st.chat_message("assistant"):
                st.markdown(item["question"])
            with st.chat_message("user"):
                st.markdown(item["answer"])
            with st.chat_message("assistant"):
                st.markdown(item["feedback"])

        with st.chat_message("assistant"):
            st.markdown(current_question)

        with st.form(key=f"interactive_interview_form_{question_number}"):
            answer = st.text_area("✍️ Your answer", height=150)
            submitted = st.form_submit_button("Submit Answer", type="primary")

        if submitted:
            if not answer.strip():
                st.warning("Please enter your answer before submitting.")
            else:
                prompt = f"""
You are an experienced interviewer and honest interview coach.
Candidate: {candidate_name}
Target role: {target_role}
Question number: {question_number} of {total_questions}

QUESTION:
{current_question}

CANDIDATE ANSWER:
{answer}

Evaluate only what the candidate actually said. Do not invent experience.
Give a score from 0 to 10, strengths, missing details and one improvement tip.

Use this format:
SCORE: [number]/10
FEEDBACK:
STRENGTHS:
IMPROVEMENT TIP:

If not the final question, finish with:
NEXT_QUESTION:
[Ask exactly one next question]

If final question, finish with:
INTERVIEW_FINISHED
[Overall assessment and next steps]
"""
                try:
                    with st.spinner("AI is evaluating your answer..."):
                        evaluation = _generate(prompt)

                    history.append({
                        "question": current_question,
                        "answer": answer.strip(),
                        "feedback": evaluation
                    })
                    st.session_state[history_key] = history

                    if "INTERVIEW_FINISHED" in evaluation or question_number >= total_questions:
                        st.session_state[active_key] = False
                        st.session_state[complete_key] = True
                        st.session_state[final_key] = evaluation
                    else:
                        marker = "NEXT_QUESTION:"
                        if marker in evaluation:
                            next_question = evaluation.split(marker, 1)[1].strip()
                        else:
                            next_question = _generate(
                                f"For a {target_role} interview, ask exactly one next question. "
                                f"Previous question: {current_question}. Candidate answer: {answer}"
                            )

                        st.session_state[count_key] = question_number + 1
                        st.session_state[question_key] = next_question

                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not evaluate your answer: {exc}")

    if st.session_state.get(complete_key, False):
        st.divider()
        st.success("🎉 Your mock interview is complete!")
        st.subheader("📊 Final Interview Feedback")
        st.markdown(st.session_state.get(final_key, "Interview completed."))

        history = st.session_state.get(history_key, [])
        scores = []

        for item in history:
            match = re.search(
                r"SCORE\s*:\s*(\d+(?:\.\d+)?)\s*/\s*10",
                item["feedback"],
                re.IGNORECASE
            )
            if match:
                scores.append(float(match.group(1)))

        if scores:
            st.metric("⭐ Average Interview Score", f"{sum(scores) / len(scores):.1f}/10")

        transcript = "\n\n".join(
            f"QUESTION {i}:\n{item['question']}\n\n"
            f"YOUR ANSWER:\n{item['answer']}\n\n"
            f"AI FEEDBACK:\n{item['feedback']}"
            for i, item in enumerate(history, start=1)
        )

        st.download_button(
            "📥 Download Interview Transcript",
            data=transcript,
            file_name="ResumeAI_Interview_Transcript.txt",
            mime="text/plain",
            key="download_interactive_interview_transcript"
        )

        if st.button("🔄 Start Another Interview", key="restart_interactive_interview"):
            for key in (history_key, active_key, question_key, count_key, complete_key, final_key):
                st.session_state.pop(key, None)
            st.rerun()


# =========================================================
# 3. RESUME PDF GENERATOR
# =========================================================

def _make_resume_pdf(
    name, email, phone, location, headline, summary,
    education, skills, projects, experience
):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, HRFlowable

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ResumeName", parent=styles["Title"],
        fontName="Helvetica-Bold", fontSize=21, leading=25,
        textColor=colors.HexColor("#242c61"),
        alignment=TA_LEFT, spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name="ResumeHeadline", parent=styles["Normal"],
        fontSize=10, leading=14,
        textColor=colors.HexColor("#555b78"), spaceAfter=5
    ))
    styles.add(ParagraphStyle(
        name="ResumeSection", parent=styles["Heading2"],
        fontSize=11, leading=14,
        textColor=colors.HexColor("#514fc7"),
        spaceBefore=11, spaceAfter=5
    ))
    styles.add(ParagraphStyle(
        name="ResumeBody", parent=styles["BodyText"],
        fontSize=9.3, leading=13,
        textColor=colors.HexColor("#263044"), spaceAfter=4
    ))

    story = [Paragraph(escape(name or "Your Name"), styles["ResumeName"])]

    contact = " | ".join(
        value.strip() for value in [email, phone, location]
        if value and value.strip()
    )
    if contact:
        story.append(Paragraph(escape(contact), styles["ResumeHeadline"]))

    if headline.strip():
        story.append(Paragraph(escape(headline.strip()), styles["ResumeHeadline"]))

    story.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor("#d9dcf2"),
        spaceBefore=4, spaceAfter=5
    ))

    sections = [
        ("PROFESSIONAL SUMMARY", summary),
        ("EDUCATION", education),
        ("TECHNICAL SKILLS", skills),
        ("PROJECTS", projects),
        ("EXPERIENCE / INTERNSHIPS", experience)
    ]

    for title, content in sections:
        if content and content.strip():
            story.append(Paragraph(title, styles["ResumeSection"]))
            for line in content.strip().splitlines():
                if line.strip():
                    safe_line = escape(line.strip()).replace("•", "&#8226;")
                    story.append(Paragraph(safe_line, styles["ResumeBody"]))

    doc.build(story)
    return buffer.getvalue()


# =========================================================
# 4. AI RESUME BUILDER
# =========================================================

def render_resume_builder(
    candidate_name, email, phone, degree, graduation_year,
    found_skills, resume_text, target_role
):
    st.header("📝 AI Resume Builder")
    st.caption("Create a professional resume using your details and download it as a PDF.")
    st.info("Enter accurate information. Review all AI-generated suggestions before using them.")

    with st.form("resume_builder_form"):
        st.subheader("👤 Personal Information")

        name = st.text_input(
            "Full Name",
            value="" if candidate_name == "Not Found" else candidate_name
        )
        contact_email = st.text_input(
            "Email Address",
            value="" if email == "Not Found" else email
        )
        contact_phone = st.text_input(
            "Phone Number",
            value="" if phone == "Not Found" else phone
        )
        location = st.text_input("Location", placeholder="Example: Hyderabad, India")
        headline = st.text_input("Professional Headline", value=target_role)

        st.divider()
        st.subheader("🎓 Professional Profile")

        summary = st.text_area("Professional Summary", height=130)
        education = st.text_area(
            "Education",
            value=" | ".join(
                value for value in [degree, graduation_year]
                if value != "Not Found"
            ),
            height=100,
            placeholder="Degree, College, Graduation Year, CGPA"
        )
        skills_text = st.text_area(
            "Technical Skills", value=", ".join(found_skills), height=100
        )

        st.divider()
        st.subheader("💼 Projects and Experience")
        projects = st.text_area(
            "Projects", height=150,
            placeholder="Project Name:\nTechnologies:\nDescription:\nYour contribution:"
        )
        experience = st.text_area(
            "Internships / Experience", height=120
        )

        submitted = st.form_submit_button(
            "✨ Generate My Resume PDF",
            type="primary",
            use_container_width=True
        )

    if submitted:
        if not name.strip():
            st.error("Please enter your name.")
        elif not summary.strip():
            st.error("Please enter your professional summary.")
        elif not education.strip():
            st.error("Please enter your education details.")
        else:
            try:
                with st.spinner("Creating your professional resume..."):
                    st.session_state["built_resume_pdf"] = _make_resume_pdf(
                        name, contact_email, contact_phone, location,
                        headline, summary, education, skills_text,
                        projects, experience
                    )
                st.success("Your resume PDF is ready!")
            except ImportError:
                st.error("ReportLab is not installed. Run: pip install reportlab")
            except Exception as exc:
                st.error(f"Resume generation failed: {exc}")

    if st.session_state.get("built_resume_pdf"):
        st.download_button(
            "📥 Download My Resume PDF",
            data=st.session_state["built_resume_pdf"],
            file_name="ResumeAI_Professional_Resume.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
            key="download_built_resume"
        )

    st.divider()
    with st.expander("🤖 Generate AI Professional Summary"):
        st.caption("Gemini uses your uploaded resume as source material.")

        if st.button("✨ Generate Summary with AI", key="suggest_resume_summary"):
            prompt = f"""
You are a professional resume writer.
Target job role: {target_role}
Write a professional 3-4 sentence resume summary.
Use only facts supported by the resume.
Do not invent experience, achievements or certifications.
Resume content:
{resume_text[:9000]}
Return only the professional summary.
"""
            try:
                with st.spinner("Gemini is writing your summary..."):
                    st.session_state["resume_summary_suggestion"] = _generate(prompt)
            except Exception as exc:
                st.error(f"AI summary generation failed: {exc}")

        if st.session_state.get("resume_summary_suggestion"):
            st.text_area(
                "AI Generated Summary",
                value=st.session_state["resume_summary_suggestion"],
                height=130,
                key="display_resume_summary_suggestion"
            )
            st.caption("Review the suggestion and copy it into the Professional Summary field.")


# =========================================================
# 5. ANALYSIS HISTORY
# =========================================================

def render_analysis_history():
    from auth import get_supabase_client

    st.header("📊 Resume Analysis History")
    st.caption("View, review and manage your previously saved resume analyses.")

    try:
        supabase = get_supabase_client()
        response = (
            supabase.table("resume_analyses")
            .select(
                "id, created_at, resume_filename, candidate_name, "
                "target_role, ats_score, match_score, ai_report"
            )
            .order("created_at", desc=True)
            .execute()
        )
        records = response.data or []

        if not records:
            st.info("No previous analyses found. Upload and analyze a resume to create your first history record.")
            return

        st.success(f"📚 {len(records)} saved analysis records found.")

        avg_ats = sum(float(r.get("ats_score") or 0) for r in records) / len(records)
        avg_match = sum(float(r.get("match_score") or 0) for r in records) / len(records)

        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("📁 Total Analyses", len(records))
        metric2.metric("📊 Average ATS Score", f"{avg_ats:.1f}/100")
        metric3.metric("🎯 Average Job Match", f"{avg_match:.1f}%")

        st.divider()

        for record in records:
            analysis_id = record.get("id")
            filename = record.get("resume_filename") or "Resume"
            candidate = record.get("candidate_name") or "Candidate"
            role = record.get("target_role") or "Not specified"
            ats = record.get("ats_score") or 0
            match = record.get("match_score") or 0
            created = record.get("created_at") or ""
            date_label = created[:10] if created else "Date unavailable"

            with st.expander(f"📄 {filename} | {role} | {date_label}"):
                st.write("**Candidate:**", candidate)
                st.write("**Target Role:**", role)
                st.write("**Analysis Date:**", created or "Not available")

                col1, col2 = st.columns(2)
                col1.metric("📊 ATS Score", f"{ats}/100")
                col2.metric("🎯 Job Match", f"{match}%")

                report = record.get("ai_report") or ""
                if report:
                    st.subheader("🤖 AI Improvement Report")
                    st.markdown(report)
                    st.download_button(
                        "📥 Download AI Report",
                        data=report,
                        file_name=f"AI_Report_{analysis_id}.txt",
                        mime="text/plain",
                        key=f"history_report_{analysis_id}"
                    )
                else:
                    st.info("No AI report was saved for this analysis.")

                st.divider()
                if st.checkbox(
                    "I want to delete this analysis",
                    key=f"confirm_delete_{analysis_id}"
                ):
                    if st.button("🗑️ Confirm Delete", key=f"delete_history_{analysis_id}"):
                        try:
                            (
                                supabase.table("resume_analyses")
                                .delete()
                                .eq("id", analysis_id)
                                .execute()
                            )
                            st.success("Analysis deleted.")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Could not delete analysis: {exc}")

    except Exception as exc:
        st.error(f"Could not load analysis history: {exc}")


# =========================================================
# 6. LIVE JOB DESCRIPTION MATCHING
# =========================================================

def render_live_job_matching(found_skills):
    st.subheader("🎯 Live Job Description Matching")
    st.write("Paste a job description to compare its required skills with your resume.")

    job_description = st.text_area(
        "Paste the complete job description",
        height=220,
        placeholder="Paste the job description here...",
        key="live_job_description"
    )

    skill_aliases = {
        "python": ["python"],
        "java": ["java"],
        "javascript": ["javascript", "js"],
        "typescript": ["typescript", "ts"],
        "html": ["html"],
        "css": ["css"],
        "react": ["react", "react.js", "reactjs"],
        "next.js": ["next.js", "nextjs"],
        "node.js": ["node.js", "nodejs"],
        "express": ["express", "express.js"],
        "sql": ["sql"],
        "mysql": ["mysql"],
        "postgresql": ["postgresql", "postgres"],
        "mongodb": ["mongodb", "mongo db"],
        "flask": ["flask"],
        "django": ["django"],
        "spring boot": ["spring boot"],
        "machine learning": ["machine learning"],
        "deep learning": ["deep learning"],
        "tensorflow": ["tensorflow"],
        "pytorch": ["pytorch"],
        "pandas": ["pandas"],
        "numpy": ["numpy"],
        "power bi": ["power bi"],
        "tableau": ["tableau"],
        "aws": ["aws", "amazon web services"],
        "azure": ["azure"],
        "docker": ["docker"],
        "kubernetes": ["kubernetes"],
        "git": ["git"],
        "github": ["github"],
        "rest api": ["rest api", "restful api"],
        "data structures": ["data structures", "dsa"],
        "algorithms": ["algorithms"],
        "c++": ["c++"],
        "c": ["c programming"],
        "communication": ["communication skills"],
        "problem solving": ["problem solving"]
    }

    if st.button("🔍 Analyze Job Match", use_container_width=True, key="analyze_live_job_match"):
        if not job_description.strip():
            st.warning("Please paste a job description first.")
            return

        resume_skills = {
            skill.strip().casefold()
            for skill in found_skills if skill and skill.strip()
        }

        aliases = {
            "react.js": "react", "reactjs": "react",
            "nodejs": "node.js", "express.js": "express",
            "postgres": "postgresql", "mongo db": "mongodb",
            "js": "javascript", "ts": "typescript",
            "dsa": "data structures"
        }
        resume_skills = {aliases.get(skill, skill) for skill in resume_skills}
        description = job_description.casefold()
        required_skills = []

        for skill, skill_names in skill_aliases.items():
            for alias in skill_names:
                pattern = r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])"
                if re.search(pattern, description):
                    required_skills.append(skill)
                    break

        if not required_skills:
            st.session_state.pop("live_jd_results", None)
            st.info("No supported skills were detected in this job description.")
            return

        matched = [s for s in required_skills if s in resume_skills]
        missing = [s for s in required_skills if s not in resume_skills]
        percentage = round(len(matched) / len(required_skills) * 100)

        st.session_state["live_jd_results"] = {
            "match_percentage": percentage,
            "required_skills": required_skills,
            "matched_skills": matched,
            "missing_skills": missing
        }

    results = st.session_state.get("live_jd_results")
    if results:
        st.divider()
        st.subheader("Job Match Results")
        st.metric("Job Match Percentage", f"{results['match_percentage']}%")
        st.progress(results["match_percentage"] / 100)

        col1, col2 = st.columns(2)
        with col1:
            st.success("✅ Skills You Have")
            for skill in results["matched_skills"]:
                st.write(f"• {skill.title()}")
            if not results["matched_skills"]:
                st.write("No matching skills found.")

        with col2:
            st.error("❌ Skills You Need")
            for skill in results["missing_skills"]:
                st.write(f"• {skill.title()}")
            if not results["missing_skills"]:
                st.write("No missing skills detected.")

        if results["missing_skills"]:
            st.subheader("📌 Recommended Next Steps")
            st.write("Focus on learning and practising:")
            st.write(", ".join(s.title() for s in results["missing_skills"]))
        else:
            st.success("Your detected skills cover all supported skills in this description.")

        st.caption("This is a skill-based estimate, not an employer's actual ATS score or a guarantee of shortlisting.")


# =========================================================
# 7. ADVANCED CAREER ANALYTICS DASHBOARD
# =========================================================

def render_career_analytics():
    from auth import get_supabase_client

    st.subheader("📈 Advanced Career Analytics")

    try:
        response = (
            get_supabase_client().table("resume_analyses")
            .select("created_at, target_role, ats_score, match_score")
            .order("created_at", desc=False)
            .execute()
        )
        records = response.data or []

        if not records:
            st.info("Save a resume analysis to see your career analytics.")
            return

        ats = [float(r.get("ats_score") or 0) for r in records]
        matches = [float(r.get("match_score") or 0) for r in records]

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Analyses", len(records))
        c2.metric("Average ATS", f"{sum(ats) / len(ats):.1f}/100")
        c3.metric("Average Job Match", f"{sum(matches) / len(matches):.1f}%")
        c4.metric("Best ATS", f"{max(ats):.1f}/100")

        chart_data = [
            {
                "Analysis": f"Analysis {i}",
                "ATS Score": ats[i - 1],
                "Job Match": matches[i - 1]
            }
            for i in range(1, len(records) + 1)
        ]

        st.subheader("Score Progress")
        st.line_chart(chart_data, x="Analysis", y=["ATS Score", "Job Match"])

        role_counts = {}
        for record in records:
            role = record.get("target_role") or "Not specified"
            role_counts[role] = role_counts.get(role, 0) + 1

        st.subheader("Analyses by Target Role")
        st.bar_chart(role_counts)
        st.caption("These are estimates based on your saved analyses.")

    except Exception as exc:
        st.error(f"Could not load career analytics: {exc}")


# =========================================================
# 8. ADVANCED RESUME OPTIMIZER
# =========================================================

def render_resume_optimizer(found_skills, resume_text, target_role):
    st.subheader("🛠️ Advanced Resume Optimizer")

    job_description = st.text_area(
        "Paste the target job description",
        height=180,
        key="optimizer_job_description"
    )

    if st.button("✨ Optimize My Resume", type="primary", key="run_resume_optimizer"):
        if not resume_text or not resume_text.strip():
            st.warning("Upload and analyze your resume first.")
        elif not job_description.strip():
            st.warning("Paste a job description first.")
        else:
            prompt = f"""
You are an ATS-aware resume coach. Compare this resume with the job description.
Target role: {target_role}
Detected skills: {', '.join(found_skills)}

RESUME:
{resume_text[:12000]}

JOB DESCRIPTION:
{job_description[:8000]}

Return:
1. Alignment summary
2. Evidenced requirements
3. Missing requirements
4. Section-by-section improvements
5. Truthful ATS keywords
6. Three example bullet rewrites based only on resume facts
7. Prioritized action checklist

Never invent skills, metrics, work experience, projects, education or certifications.
Clearly mark anything the candidate must verify.
"""
            try:
                with st.spinner("Gemini is optimizing your resume..."):
                    st.session_state["resume_optimizer_result"] = _generate(prompt)
            except Exception as exc:
                st.error(f"Resume optimization failed: {exc}")

    result = st.session_state.get("resume_optimizer_result")
    if result:
        st.markdown(result)
        st.download_button(
            "📥 Download Optimization Report",
            data=result,
            file_name="ResumeAI_Optimization_Report.txt",
            mime="text/plain",
            key="download_resume_optimizer_report"
        )


# =========================================================
# 9. VOICE-BASED AI INTERVIEW
# =========================================================

def render_voice_interview(candidate_name, target_role, found_skills):
    st.subheader("🎙️ Voice-Based AI Interview")
    st.caption("Generate a question, record your answer and receive feedback.")

    if not hasattr(st, "audio_input"):
        st.warning("Your Streamlit version does not provide microphone recording. Upgrade Streamlit to enable it.")
        return

    question_key = "voice_interview_question"
    feedback_key = "voice_interview_feedback"

    if st.button("Generate Voice Interview Question", key="voice_interview_new_question"):
        prompt = (
            f"Act as a technical interviewer for {target_role}. "
            f"Candidate: {candidate_name}. Skills: {', '.join(found_skills)}. "
            "Ask exactly one concise question. Return only the question."
        )
        try:
            with st.spinner("Generating question..."):
                st.session_state[question_key] = _generate(prompt)
            st.session_state.pop(feedback_key, None)
        except Exception as exc:
            st.error(f"Could not generate question: {exc}")

    question = st.session_state.get(question_key)
    if not question:
        st.info("Generate a question to begin.")
        return

    st.info(question)
    audio = st.audio_input("Record your answer")

    if audio is not None:
        st.audio(audio)

        if st.button("Evaluate My Spoken Answer", type="primary", key="evaluate_voice_answer"):
            try:
                from google import genai

                api_key = os.getenv("GEMINI_API_KEY", "").strip()
                if not api_key:
                    raise ValueError("GEMINI_API_KEY is missing from your .env file.")

                client = genai.Client(api_key=api_key)
                audio_part = genai.types.Part.from_bytes(
                    data=audio.getvalue(),
                    mime_type=audio.type or "audio/wav"
                )

                prompt = f"""
You are a supportive technical interviewer.
Role: {target_role}
Question: {question}

Listen to the attached audio. Provide a short transcript if intelligible,
then score the answer out of 10, identify strengths and missing details,
and give one practical improvement tip.
Do not assume inaudible content.
"""
                with st.spinner("Gemini is evaluating your spoken answer..."):
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[prompt, audio_part]
                    )

                feedback = (response.text or "").strip()
                if not feedback:
                    raise RuntimeError("Gemini returned an empty evaluation.")

                st.session_state[feedback_key] = feedback

            except Exception as exc:
                st.error(f"Voice evaluation failed: {exc}")

    if st.session_state.get(feedback_key):
        st.subheader("AI Voice Feedback")
        st.markdown(st.session_state[feedback_key])


# =========================================================
# 10. AI CODING ASSESSMENT MODULE
# =========================================================

def render_coding_assessment(target_role, found_skills):
    st.subheader("💻 AI Coding Assessment")

    language = st.selectbox(
        "Programming language",
        ["Python", "Java", "JavaScript", "C++"],
        key="coding_assessment_language"
    )
    difficulty = st.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Hard"],
        index=1,
        key="coding_assessment_difficulty"
    )

    if st.button("Generate Coding Question", type="primary", key="generate_coding_question"):
        prompt = f"""
Create one original {difficulty} coding interview problem for a {target_role} candidate.
Candidate skills: {', '.join(found_skills)}.
Language: {language}.

Include title, problem statement, input/output format, constraints and two sample
input/output pairs. Do not provide the solution. Make the problem unambiguous.
"""
        try:
            with st.spinner("Generating coding challenge..."):
                st.session_state["coding_assessment_question"] = _generate(prompt)

            st.session_state.pop("coding_assessment_feedback", None)
            st.session_state["coding_assessment_language_saved"] = language

        except Exception as exc:
            st.error(f"Could not generate question: {exc}")

    question = st.session_state.get("coding_assessment_question")

    if question:
        st.markdown(question)

        saved_language = st.session_state.get(
            "coding_assessment_language_saved", language
        )
        code = st.text_area(
            f"Write your {saved_language} solution",
            height=300,
            key="coding_assessment_code"
        )

        if st.button("Submit Code for AI Review", key="submit_coding_assessment"):
            if not code.strip():
                st.warning("Write your solution before submitting.")
            else:
                prompt = f"""
You are a careful coding interviewer.
Review this solution in {saved_language}.

PROBLEM:
{question}

CANDIDATE CODE:
{code}

Do not claim the code was executed.
Assess likely correctness, algorithm, time and space complexity,
edge cases and readability. Explain bugs and give hints, score out of 10,
and improvement advice. If useful, provide a corrected solution separately
and label it as a suggested solution.
"""
                try:
                    with st.spinner("Reviewing your code..."):
                        st.session_state["coding_assessment_feedback"] = _generate(prompt)
                except Exception as exc:
                    st.error(f"Code review failed: {exc}")

    feedback = st.session_state.get("coding_assessment_feedback")
    if feedback:
        st.subheader("AI Code Review")
        st.markdown(feedback)
        st.download_button(
            "📥 Download Code Review",
            data=feedback,
            file_name="ResumeAI_Coding_Assessment.txt",
            mime="text/plain",
            key="download_coding_assessment"
        )
# =========================================================
# CAREER GROWTH TOOLKIT - DROPDOWN NAVIGATION
# =========================================================

def render_career_features(
    candidate_name,
    email,
    phone,
    degree,
    graduation_year,
    found_skills,
    job_role,
    job_requirements,
    matched_skills,
    missing_skills,
    match_percentage,
    resume_text
):

    st.divider()
    st.header("🚀 Career Growth Toolkit")

    st.caption(
        "Explore your career tools using the menu below."
    )

    tools = {
        "🎯 Job Recommendations": "jobs",
        "🎤 AI Interview": "interview",
        "📝 Resume Builder": "builder",
        "📊 Analysis History": "history",
        "🔎 Live JD Match": "jd_match",
        "📈 Career Analytics": "analytics",
        "🛠️ Resume Optimizer": "optimizer",
        "🎙️ Voice Interview": "voice",
        "💻 Coding Assessment": "coding",
    }

    selected_tool = st.selectbox(
        "Choose a Career Tool",
        list(tools.keys()),
        key="career_tool_selector",
    )

    selected_key = tools[selected_tool]

    st.divider()

    # -----------------------------------------------------
    # JOB RECOMMENDATIONS
    # -----------------------------------------------------

    if selected_key == "jobs":

        render_smart_job_recommendations(
            found_skills,
            job_requirements,
            job_role,
        )

    # -----------------------------------------------------
    # AI INTERVIEW
    # -----------------------------------------------------

    elif selected_key == "interview":

        render_interview_practice(
            candidate_name,
            job_role,
            found_skills,
            matched_skills,
            missing_skills,
        )

    # -----------------------------------------------------
    # RESUME BUILDER
    # -----------------------------------------------------

    elif selected_key == "builder":

        render_resume_builder(
            candidate_name,
            email,
            phone,
            degree,
            graduation_year,
            found_skills,
            resume_text,
            job_role,
        )

    # -----------------------------------------------------
    # ANALYSIS HISTORY
    # -----------------------------------------------------

    elif selected_key == "history":

        render_analysis_history()

    # -----------------------------------------------------
    # LIVE JOB DESCRIPTION MATCHING
    # -----------------------------------------------------

    elif selected_key == "jd_match":

        render_live_job_matching(
            found_skills
        )

    # -----------------------------------------------------
    # CAREER ANALYTICS
    # -----------------------------------------------------

    elif selected_key == "analytics":

        render_career_analytics()

    # -----------------------------------------------------
    # RESUME OPTIMIZER
    # -----------------------------------------------------

    elif selected_key == "optimizer":

        render_resume_optimizer(
            found_skills,
            resume_text,
            job_role,
        )

    # -----------------------------------------------------
    # VOICE INTERVIEW
    # -----------------------------------------------------

    elif selected_key == "voice":

        render_voice_interview(
            candidate_name,
            job_role,
            found_skills,
        )

    # -----------------------------------------------------
    # CODING ASSESSMENT
    # -----------------------------------------------------

    elif selected_key == "coding":

        render_coding_assessment(
            job_role,
            found_skills,
        )