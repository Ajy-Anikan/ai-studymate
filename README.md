# AI StudyMate

**Document Q&A + Learning Companion** built for the **DevNest.code Gen AI Internship**.

AI StudyMate helps students upload study PDFs, ask questions with exact file name and page number citations, understand tough concepts simply, practice with quizzes and flashcards, and track weak topics—all using a **100% free (₹0)** tech stack.

---

## Core Features (6 Modules)

1. **PDF Document Processing** — Extracts text page-by-page using PyMuPDF while keeping exact filename and page metadata, then splits content into overlapping chunks.
2. **Source-Backed Q&A** — Retrieves the most relevant passages and displays the exact supporting file name and page number.
3. **Explanations & Summaries** — Explains difficult concepts in plain English with examples, topic summaries, and quick revision notes.
4. **Quizzes & Flashcards** — Generates MCQs and short-answer questions (with answers and explanations) plus revision flashcards.
5. **Learning Progress Tracking** — Stores quiz scores and mistakes in SQLite, maps errors to topics, and highlights weak areas to revise.
6. **Strict Grounded Responses** — Answers come strictly from uploaded PDFs. When the document does not contain the answer, the app clearly states the information is unavailable instead of guessing.

## Exam-Focused Enhancements

- **Up to 1 GB PDF Upload Support** — Configured via `.streamlit/config.toml` (`maxUploadSize = 1024`) using disk streaming and batched local FAISS indexing to keep RAM usage low.
- **Past Question Paper (QP) Pattern Mode** — Optional second PDF upload to extract section counts, marks split, question style, and repeated topics to generate mock papers strictly grounded in the uploaded study PDF.
- **2-Line Last-Minute Revision Sheet** — Summarizes each main topic in strictly 2 lines (core idea + exam trigger with page citation), downloadable for quick revision.

---

## Tech Stack (₹0 Free)

| Component | Tool |
| --- | --- |
| Language | Python 3.11+ |
| Web Interface | Streamlit |
| PDF Extraction | PyMuPDF (`fitz`) |
| Embeddings | Sentence-Transformers (`all-MiniLM-L6-v2`, local CPU) |
| Vector Search | FAISS (`faiss-cpu`, saved locally on disk) |
| LLM API | Google Gemini API (Free Tier via Google AI Studio) |
| Progress Database | SQLite (`sqlite3`, built into Python) |
| Config & Secrets | `python-dotenv` (`.env` excluded via `.gitignore`) |

---

## Project Structure

```text
ai-studymate/
├── .streamlit/
│   └── config.toml      # Raises upload limit to 1024 MB (1 GB)
├── docs/                # Planning report & architecture diagram
├── src/                 # PDF processing, RAG engine, learning & SQLite modules
├── .env.example         # Placeholder environment variables (safe to commit)
├── .gitignore           # Blocks .env, venv, uploads, vector cache & DB files
├── requirements.txt     # Python dependencies
└── README.md
```

---

## Setup Instructions (Run Locally)

1. **Clone the repository**
   ```bash
   git clone [https://github.com/Ajy-Anikan/ai-studymate.git](https://github.com/Ajy-Anikan/ai-studymate.git)
   cd ai-studymate
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows (PowerShell):
   venv\Scripts\activate
   # Mac / Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your free Gemini API key**
   - Get a free key from [Google AI Studio](https://aistudio.google.com/).
   - Copy `.env.example` to `.env` and paste your key:
     ```env
     GEMINI_API_KEY=your_real_gemini_api_key_here
     ```
   - Never commit `.env` to GitHub.

5. **Run the app** *(once `app.py` is added)*
   ```bash
   streamlit run app.py
   ```

---

## Security & Privacy Notes

- Real API keys stay strictly inside local `.env` (blocked by `.gitignore`).
- Temporary uploads (`temp_uploads/`), vector indexes (`faiss_index/`), and local quiz databases (`*.db`) are also excluded from Git.
- Only public or non-confidential study PDFs are used with the Gemini free tier.

---

**Author:** Arunachalam ([@Ajy-Anikan](https://github.com/Ajy-Anikan))
