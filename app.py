import streamlit as st
import ollama
from prompts import SYSTEM_PROMPT
from generator import generate_documents, save_documents
from data_handler import save_user_data, create_session_folder
from validator import validate_input, detect_field

st.set_page_config(page_title="CV Generator", page_icon="📄", layout="wide")

st.markdown("""
<style>
    .main { background-color: #0f1117; }
    .stChatMessage { border-radius: 12px; margin-bottom: 8px; }
    .stTextInput > div > div > input { border-radius: 20px; }
    .progress-text { font-size: 13px; color: #888; margin-bottom: 4px; }
    .sidebar-info { background-color: #1e2130; padding: 12px; border-radius: 8px; margin-bottom: 10px; }
    .doc-box { background-color: #1e2130; padding: 16px; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

QUESTIONS_ORDER = [
    "name", "email", "phone", "location", "linkedin",
    "education", "experience", "skills", "projects", "certifications", "general"
]

QUESTION_LABELS = {
    "name": "Full Name",
    "email": "Email Address",
    "phone": "Phone Number",
    "location": "Location",
    "linkedin": "LinkedIn",
    "education": "Education",
    "experience": "Work Experience",
    "skills": "Skills",
    "projects": "Projects",
    "certifications": "Certifications",
    "general": "Additional Info"
}

if "messages" not in st.session_state:
    st.session_state.messages = []
if "jd_submitted" not in st.session_state:
    st.session_state.jd_submitted = False
if "job_descriptions" not in st.session_state:
    st.session_state.job_descriptions = []
if "documents_generated" not in st.session_state:
    st.session_state.documents_generated = False
if "folder" not in st.session_state:
    st.session_state.folder = None
if "user_name" not in st.session_state:
    st.session_state.user_name = "applicant"
if "current_field" not in st.session_state:
    st.session_state.current_field = "name"
if "cv_text" not in st.session_state:
    st.session_state.cv_text = ""
if "cover_letter_text" not in st.session_state:
    st.session_state.cover_letter_text = ""
if "questions_answered" not in st.session_state:
    st.session_state.questions_answered = 0

with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/resume.png", width=60)
    st.title("CV Generator")
    st.caption("Powered by Llama 3")
    st.divider()

    if st.session_state.jd_submitted and not st.session_state.documents_generated:
        st.markdown("### Progress")
        progress = min(st.session_state.questions_answered / len(QUESTIONS_ORDER), 1.0)
        st.progress(progress)
        current_label = QUESTION_LABELS.get(st.session_state.current_field, "Info")
        st.markdown(f"<p class='progress-text'>Currently collecting: <b>{current_label}</b></p>", unsafe_allow_html=True)
        st.markdown(f"<p class='progress-text'>Step {min(st.session_state.questions_answered + 1, len(QUESTIONS_ORDER))} of {len(QUESTIONS_ORDER)}</p>", unsafe_allow_html=True)
        st.divider()

    if st.session_state.user_name != "applicant":
        st.markdown("### Session Info")
        st.markdown(f"👤 **Name:** {st.session_state.user_name}")
        st.markdown(f"📋 **JDs:** {len(st.session_state.job_descriptions)}")
        if st.session_state.folder:
            st.markdown(f"💾 **Saved to:** `{st.session_state.folder}`")
        st.divider()

    if st.session_state.documents_generated:
        st.success("✅ Documents Ready")
        st.divider()

    if st.session_state.jd_submitted:
        if st.button("🔄 Start Over"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

if not st.session_state.jd_submitted:
    st.markdown("## 📄 CV & Cover Letter Generator")
    st.markdown("Enter your job descriptions below and I'll guide you through creating a tailored CV and Cover Letter.")
    st.divider()

    col1, col2 = st.columns([2, 1])
    with col1:
        num_jds = st.number_input("How many job descriptions?", min_value=1, max_value=5, value=1)
        jds = []
        for i in range(int(num_jds)):
            jd = st.text_area(f"Job Description {i+1}", height=150, key=f"jd_{i}", placeholder="Paste the job description here...")
            jds.append(jd)

        if st.button("Start →", type="primary"):
            if all(jd.strip() for jd in jds):
                st.session_state.job_descriptions = jds
                st.session_state.jd_submitted = True

                jd_text = ""
                for i, jd in enumerate(jds):
                    jd_text += f"\nJob Description {i+1}:\n{jd}\n"

                st.session_state.messages = [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Here are the job descriptions I am applying for:\n{jd_text}\nPlease start collecting my information."}
                ]

                response = ollama.chat(model="llama3", messages=st.session_state.messages)
                reply = response["message"]["content"]
                st.session_state.messages.append({"role": "assistant", "content": reply})
                st.session_state.current_field = detect_field(reply)
                st.rerun()
            else:
                st.error("Please fill in all job descriptions.")

    with col2:
        st.markdown("### How it works")
        st.markdown("""
        1. 📋 Enter job description(s)
        2. 💬 Answer a few questions
        3. 📄 Get your tailored CV
        4. ✉️ Get your Cover Letter
        5. ⬇️ Download both files
        """)

else:
    st.markdown(f"## 💬 Let's build your CV")
    
    for msg in st.session_state.messages:
        if msg["role"] == "assistant":
            with st.chat_message("assistant", avatar="🤖"):
                st.write(msg["content"])
        elif msg["role"] == "user" and msg["content"] != st.session_state.messages[1]["content"]:
            with st.chat_message("user", avatar="👤"):
                st.write(msg["content"])

    if st.session_state.documents_generated:
        st.divider()
        st.markdown("## 📄 Your Documents")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 📋 CV")
            st.text_area("", st.session_state.cv_text, height=500, key="cv_display")
            st.download_button(
                "⬇️ Download CV",
                st.session_state.cv_text,
                file_name=f"cv_{st.session_state.user_name.replace(' ', '_').lower()}.txt",
                type="primary"
            )

        with col2:
            st.markdown("### ✉️ Cover Letter")
            st.text_area("", st.session_state.cover_letter_text, height=500, key="cl_display")
            st.download_button(
                "⬇️ Download Cover Letter",
                st.session_state.cover_letter_text,
                file_name=f"cover_letter_{st.session_state.user_name.replace(' ', '_').lower()}.txt",
                type="primary"
            )

        st.divider()
        st.markdown("### ✏️ Want to make changes?")
        edit_col1, edit_col2 = st.columns([3, 1])
        with edit_col1:
            edit_request = st.text_input("", placeholder="e.g. Add Docker to my skills, make the summary more confident...")
        with edit_col2:
            st.markdown("<br>", unsafe_allow_html=True)
            apply = st.button("Apply Changes", type="primary")

        if apply and edit_request.strip():
            with st.spinner("Regenerating documents..."):
                st.session_state.messages.append({
                    "role": "user",
                    "content": f"Please update the documents with these changes: {edit_request}"
                })
                response = ollama.chat(model="llama3", messages=st.session_state.messages)
                reply = response["message"]["content"]
                st.session_state.messages.append({"role": "assistant", "content": reply})

                if "=== CV ===" in reply and "=== COVER LETTER ===" in reply:
                    parts = reply.split("=== COVER LETTER ===")
                    st.session_state.cv_text = parts[0].replace("=== CV ===", "").strip()
                    st.session_state.cover_letter_text = parts[1].strip()

                st.rerun()

    else:
        user_input = st.chat_input("Type your answer here...")

        if user_input:
            is_valid, error_message = validate_input(st.session_state.current_field, user_input)

            if not is_valid:
                st.error(f"⚠️ {error_message}")
            else:
                if st.session_state.current_field == "name" and st.session_state.user_name == "applicant":
                    st.session_state.user_name = user_input
                    st.session_state.folder = create_session_folder(user_input)

                st.session_state.messages.append({"role": "user", "content": user_input})

                with st.spinner("Thinking..."):
                    response = ollama.chat(model="llama3", messages=st.session_state.messages)
                    reply = response["message"]["content"]

                st.session_state.messages.append({"role": "assistant", "content": reply})
                st.session_state.questions_answered += 1
                st.session_state.current_field = detect_field(reply)

                if "generating your cv and cover letter now" in reply.lower():
                    with st.spinner("Generating your CV and Cover Letter..."):
                        output, st.session_state.messages = generate_documents(
                            st.session_state.messages,
                            st.session_state.job_descriptions
                        )

                    if "=== CV ===" in output and "=== COVER LETTER ===" in output:
                        parts = output.split("=== COVER LETTER ===")
                        st.session_state.cv_text = parts[0].replace("=== CV ===", "").strip()
                        st.session_state.cover_letter_text = parts[1].strip()

                    if st.session_state.folder:
                        save_documents(output, st.session_state.folder)
                        save_user_data(
                            st.session_state.messages,
                            st.session_state.job_descriptions,
                            st.session_state.folder
                        )

                    st.session_state.documents_generated = True

                st.rerun()