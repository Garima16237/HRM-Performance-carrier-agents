import streamlit as st
from groq import Groq
from docx import Document

client = Groq(api_key=st.secrets["GROQ_API_KEY"])
MODEL = st.secrets.get("GROQ_MODEL", "llama-3.3-70b-versatile")


# ---------- BASIC LLM CALL (NON-CHAT TASKS) ----------
def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    )
    return response.choices[0].message.content


# ---------- CONTINUOUS HR CHATBOT ----------
def hr_chatbot(chat_history: list) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=chat_history,
        temperature=0.4
    )
    return response.choices[0].message.content


# ---------- OBJECTIVE GENERATION ----------
def generate_objectives(role: str) -> str:
    prompt = f"""
    Create 5 performance objectives for a {role}.
    Each objective must be written as a question.
    Use professional corporate tone.
    """
    return call_llm(prompt)


# ---------- PROMOTION EVALUATION ----------
def evaluate_promotion(role, employee_inputs, manager_feedback, rating):
    prompt = f"""
    Role: {role}

    Employee self review:
    {employee_inputs}

    Manager feedback:
    {manager_feedback}

    Manager rating: {rating}/5

    1. Promotion eligibility (Yes / No)
    2. Reason
    3. Skill improvement plan (3 items)
    """
    return call_llm(prompt)


# ---------- REPORT GENERATION ----------
def generate_report(role, objectives, employee_inputs, manager_feedback, evaluation):
    doc = Document()
    doc.add_heading("Employee Performance & Promotion Report", 1)

    doc.add_paragraph(f"Role: {role}")

    doc.add_heading("Objectives", 2)
    doc.add_paragraph(objectives)

    doc.add_heading("Employee Self Review", 2)
    doc.add_paragraph(employee_inputs)

    doc.add_heading("Manager Review", 2)
    doc.add_paragraph(manager_feedback)

    doc.add_heading("Final Decision", 2)
    doc.add_paragraph(evaluation)

    path = "promotion_report.docx"
    doc.save(path)
    return path
