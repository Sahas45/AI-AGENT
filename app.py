import streamlit as st
from question_generator import start_interview, next_question

# ----------------- PAGE SETTINGS -----------------
st.set_page_config(page_title="AI Multi-Agent Interview", layout="wide")

# ----------------- CUSTOM UI (optional gradient) -----------------
st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #a8c8ff, #d0b3ff);
}
.chat-box {
    max-height: 65vh;
    overflow-y: auto;
    padding: 10px;
}
.bubble {
    padding: 12px 16px;
    margin-bottom: 10px;
    border-radius: 12px;
    max-width: 80%;
    font-size: 16px;
    line-height: 1.4;
}
.interviewer {
    background: #e6f0ff;
    color: #003a8c;
    border: 1px solid #b7d0ff;
}
.candidate {
    background: #e6ffe6;
    color: #145c14;
    border: 1px solid #baffc0;
    margin-left: auto;
}
.evaluation {
    background: #fff3c4;
    color: #6b5600;
    border: 1px solid #ffe58a;
}
</style>
""", unsafe_allow_html=True)


# ----------------- RESET SESSION IF CORRUPTED -----------------
if "session" not in st.session_state:
    st.session_state.session = None
    st.session_state.chat = []
    st.session_state.answer_key = 0


# ----------------- MAIN LAYOUT -----------------
col1, col2 = st.columns([1, 2])

# ----------------- LEFT PANEL -----------------
with col1:
    st.header("Start Interview")

    branch = st.selectbox("Branch", ["CSE", "AI", "ENTC", "CIVIL", "MECH"])
    role = st.text_input("Job Role (e.g., Backend Engineer)")

    if st.button("Start Interview"):
        if role.strip() == "":
            st.error("Please enter a job role.")
        else:
            res = start_interview(branch, role)

            st.session_state.session = res["session"]

            # FIRST QUESTION (now a string)
            st.session_state.chat = [
                {"speaker": "Interviewer", "text": res["question"]}
            ]

            st.session_state.answer_key = 0
            st.rerun()


# ----------------- RIGHT PANEL: CHAT -----------------
with col2:
    st.header("Live Multi-Agent Interview")

    if st.session_state.session is None:
        st.info("Start an interview from the left.")
    else:
        # Show chat messages
        st.markdown("<div class='chat-box'>", unsafe_allow_html=True)

        for msg in st.session_state.chat:
            cls = "interviewer"
            if msg["speaker"] == "Candidate":
                cls = "candidate"
            elif msg["speaker"] == "Evaluation":
                cls = "evaluation"

            st.markdown(
                f"<div class='bubble {cls}'><b>{msg['speaker']}:</b> {msg['text']}</div>",
                unsafe_allow_html=True
            )

        st.markdown("</div>", unsafe_allow_html=True)

        # Answer input (reset by key)
        key = f"answer_{st.session_state.answer_key}"
        answer = st.text_area("Your Answer:", key=key)

        if st.button("Submit Answer"):
            if answer.strip() == "":
                st.warning("Please write an answer first.")
            else:
                result = next_question(st.session_state.session, answer)

                # Store candidate answer
                st.session_state.chat.append(
                    {"speaker": "Candidate", "text": answer}
                )

                # Store AI evaluation
                st.session_state.chat.append(
                    {"speaker": "Evaluation", "text": result["feedback"]}
                )

                # Check if done
                if result.get("done"):
                    st.session_state.chat.append(
                        {"speaker": "System", "text": "Interview completed. 🎉"}
                    )
                else:
                    st.session_state.chat.append(
                        {"speaker": "Interviewer", "text": result["next_question"]}
                    )

                st.session_state.session = result["session"]
                st.session_state.answer_key += 1
                st.rerun()


# ----------------- DEBUG (OPTIONAL) -----------------
with st.expander("Show Raw Session Data"):
    st.json(st.session_state.get("session"))
