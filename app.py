import pandas as pd
import streamlit as st

from db import fetch_quiz_results, init_db, insert_quiz_result
from llm_service import answer_question, generate_quiz, generate_summary
from pdf_utils import extract_and_chunk_pdf
from vector_store import add_chunks, reset_collection, similarity_search

st.set_page_config(page_title="AI StudyMate", page_icon="📚", layout="wide")
init_db()

# Initialize session state
if "active_filename" not in st.session_state:
    st.session_state.active_filename = None
if "full_text" not in st.session_state:
    st.session_state.full_text = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "summary" not in st.session_state:
    st.session_state.summary = ""
if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = []
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False

# Sidebar: PDF Upload & Processing
with st.sidebar:
    st.header("📄 Document Upload")
    uploaded_file = st.file_uploader("Upload study notes (PDF)", type=["pdf"])
    process_btn = st.button("Process Document", use_container_width=True)

    if process_btn:
        if uploaded_file is None:
            st.warning("Please upload a PDF file first.")
        else:
            with st.spinner("Extracting, chunking, and indexing PDF..."):
                pdf_bytes = uploaded_file.read()
                chunks, full_text = extract_and_chunk_pdf(
                    pdf_bytes=pdf_bytes,
                    filename=uploaded_file.name,
                )
                reset_collection()
                num_added = add_chunks(chunks)

                st.session_state.active_filename = uploaded_file.name
                st.session_state.full_text = full_text
                st.session_state.chat_history = []
                st.session_state.summary = ""
                st.session_state.quiz_questions = []
                st.session_state.quiz_submitted = False

                st.success(f"Indexed {num_added} chunks from {uploaded_file.name}.")

    st.divider()
    if st.session_state.active_filename:
        st.success(f"Active Document: **{st.session_state.active_filename}**")
    else:
        st.info("No document processed yet.")

st.title("📚 AI StudyMate")
st.caption("RAG-powered study assistant built with Streamlit, PyMuPDF, ChromaDB, and Gemini")

tab_qa, tab_summary, tab_quiz, tab_dashboard = st.tabs(
    ["💬 Chat Q&A", "📝 Summary", "🧠 Quiz", "📊 Progress Dashboard"]
)

# Tab 1: Chat Q&A
with tab_qa:
    st.subheader("Ask Questions About Your Notes")
    if not st.session_state.active_filename:
        st.info("Upload and process a PDF in the sidebar to start asking questions.")
    else:
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
                if msg["role"] == "assistant" and msg.get("pages"):
                    pages_str = ", ".join(str(p) for p in msg["pages"])
                    st.info(f"Source Page(s): {pages_str}")

        user_query = st.chat_input("Ask a question from your uploaded notes...")
        if user_query:
            st.session_state.chat_history.append({"role": "user", "content": user_query})
            with st.chat_message("user"):
                st.write(user_query)

            with st.chat_message("assistant"):
                with st.spinner("Searching notes and generating answer..."):
                    retrieved = similarity_search(user_query, k=4)
                    result = answer_question(user_query, retrieved)
                    answer_text = result["answer"]
                    pages = result["pages"]

                st.write(answer_text)
                if pages:
                    pages_str = ", ".join(str(p) for p in pages)
                    st.info(f"Source Page(s): {pages_str}")

            st.session_state.chat_history.append(
                {
                    "role": "assistant",
                    "content": answer_text,
                    "pages": pages,
                }
            )

# Tab 2: Summary
with tab_summary:
    st.subheader("Document Summary")
    if not st.session_state.active_filename:
        st.info("Upload and process a PDF in the sidebar to generate a summary.")
    else:
        if st.button("Generate Summary"):
            with st.spinner("Generating structured summary..."):
                st.session_state.summary = generate_summary(st.session_state.full_text)

        if st.session_state.summary:
            st.markdown(st.session_state.summary)

# Tab 3: Quiz
with tab_quiz:
    st.subheader("Practice Quiz")
    if not st.session_state.active_filename:
        st.info("Upload and process a PDF in the sidebar to generate a quiz.")
    else:
        if st.button("Generate Quiz"):
            with st.spinner("Generating 5 MCQs from your notes..."):
                st.session_state.quiz_questions = generate_quiz(
                    st.session_state.full_text, num_questions=5
                )
                st.session_state.quiz_submitted = False

        questions = st.session_state.quiz_questions
        if questions:
            with st.form("quiz_form"):
                user_answers = []
                for idx, q in enumerate(questions):
                    st.markdown(f"**Q{idx + 1}. {q['question']}**")
                    st.caption(f"Topic: {q.get('topic', 'General')}")
                    choice = st.radio(
                        label=f"Select an answer for Q{idx + 1}",
                        options=q["options"],
                        key=f"quiz_q_{idx}",
                        label_visibility="collapsed",
                    )
                    user_answers.append(choice)
                    st.divider()

                submitted = st.form_submit_button("Submit Quiz")

            if submitted:
                score = 0
                weak_topics: list[str] = []
                all_topics: list[str] = []

                for q, ans in zip(questions, user_answers):
                    topic = q.get("topic", "General")
                    if topic not in all_topics:
                        all_topics.append(topic)
                    if ans == q["correct_answer"]:
                        score += 1
                    else:
                        if topic not in weak_topics:
                            weak_topics.append(topic)

                total = len(questions)
                weak_areas_str = ", ".join(weak_topics) if weak_topics else "None"
                topics_str = ", ".join(all_topics) if all_topics else "General"

                insert_quiz_result(
                    topic=topics_str,
                    score=score,
                    total=total,
                    weak_areas=weak_areas_str,
                )

                st.success(f"Your Score: {score} / {total}")
                if weak_topics:
                    st.warning(f"Weak Areas to Review: {weak_areas_str}")
                else:
                    st.balloons()

# Tab 4: Progress Dashboard
with tab_dashboard:
    st.subheader("Study Progress Dashboard")
    results = fetch_quiz_results()
    if not results:
        st.info("No quiz attempts recorded yet. Complete a quiz in Tab 3 to see your progress.")
    else:
        df = pd.DataFrame(results)
        df["percentage"] = (df["score"] / df["total"]) * 100

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Quizzes", len(df))
        col2.metric("Average Score", f"{df['percentage'].mean():.1f}%")
        col3.metric("Latest Score", f"{df.iloc[0]['score']} / {df.iloc[0]['total']}")

        st.markdown("### Quiz Score History")
        chart_df = df.sort_values("id")[["id", "percentage"]].set_index("id")
        st.line_chart(chart_df)

        st.markdown("### Topics Covered & Weak Areas")
        st.dataframe(
            df[["timestamp", "topic", "score", "total", "weak_areas"]],
            use_container_width=True,
            hide_index=True,
        )
