import streamlit as st
import agent

st.set_page_config(page_title="Performance Goal Agent", layout="wide")

# Sidebar
with st.sidebar:
    st.image("https://www.gartner.com/pi/vendorimages/compunnel_1697620403838.png")
    st.markdown("### Compunnel HR AI")
    st.caption("Performance • Promotion • Career Growth")

# Session state
for key in ["objectives", "employee_answers", "employee_submitted"]:
    st.session_state.setdefault(key, None)

tabs = st.tabs([
    "🎯 Generate Objectives",
    "🧑‍💼 Employee Goal Sheet",
    "👨‍💼 Manager Review",
    "🤖 HR Chatbot"
])

# ---------------- TAB 1 ----------------
with tabs[0]:
    st.header("🎯 Generate Goals")

    role = st.text_input("Enter Role / Job Title", "Data Scientist")

    if st.button("Generate Objectives"):
        st.session_state.objectives = agent.generate_objectives(role)
        st.session_state.role = role
        st.success("Objectives generated successfully")

        st.text_area("Generated Objectives", st.session_state.objectives, height=300)

# ---------------- TAB 2 ----------------
with tabs[1]:
    st.header("🧑‍💼 Employee Goal Sheet")

    if not st.session_state.objectives:
        st.info("Generate objectives first.")
    else:
        st.text_area("Objectives", st.session_state.objectives, height=250, disabled=True)

        employee_input = st.text_area(
            "Answer each objective with progress & examples"
        )

        if st.button("Submit Self Review"):
            st.session_state.employee_answers = employee_input
            st.session_state.employee_submitted = True
            st.success("Self review submitted for manager review")

# ---------------- TAB 3 ----------------
with tabs[2]:
    st.header("👨‍💼 Manager Review & Promotion Decision")

    if not st.session_state.employee_submitted:
        st.info("Waiting for employee submission.")
    else:
        manager_rating = st.slider("Manager Rating (1–5)", 1, 5, 3)
        manager_feedback = st.text_area("Manager Feedback")

        if st.button("Evaluate & Generate Report"):
            evaluation = agent.evaluate_promotion(
                st.session_state.role,
                st.session_state.employee_answers,
                manager_feedback,
                manager_rating
            )

            st.subheader("📊 Promotion Decision")
            st.write(evaluation)

            report_path = agent.generate_report(
                st.session_state.role,
                st.session_state.objectives,
                st.session_state.employee_answers,
                manager_feedback,
                evaluation
            )

            with open(report_path, "rb") as f:
                st.download_button(
                    "⬇ Download Promotion Report",
                    f,
                    file_name="promotion_report.docx"
                )

# ---------------- TAB 4: HR CHATBOT ----------------
with tabs[3]:
    st.header("🤖 HR Chatbot (Continuous Chat)")

    # Initialize chat history ONCE
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {
                "role": "system",
                "content": (
                    "You are a professional HR assistant. "
                    "You help employees with performance reviews, goals, "
                    "promotion criteria, and skill development. "
                    "Maintain conversation context."
                )
            }
        ]

    # Function to handle sending message
    def send_message():
        user_msg = st.session_state.user_input.strip()
        if not user_msg:
            return

        # Add user message
        st.session_state.chat_history.append(
            {"role": "user", "content": user_msg}
        )

        # Get AI reply with FULL history
        reply = agent.hr_chatbot(st.session_state.chat_history)

        # Add assistant reply
        st.session_state.chat_history.append(
            {"role": "assistant", "content": reply}
        )

        # Clear input
        st.session_state.user_input = ""

    # Display chat messages
    for msg in st.session_state.chat_history[1:]:
        if msg["role"] == "user":
            st.markdown(f"🧑 **You:** {msg['content']}")
        else:
            st.markdown(f"🤖 **HR Bot:** {msg['content']}")

    # Chat input (KEY FIX)
    st.text_input(
        "Ask HR-related questions",
        key="user_input",
        on_change=send_message
    )

    # Optional clear chat
    if st.button("🧹 Clear Chat"):
        st.session_state.chat_history = st.session_state.chat_history[:1]

