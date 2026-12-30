import json
import os
from typing import Any
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

NOT_IN_NOTES_MSG = "Sorry, this is not in the uploaded notes."
DEFAULT_MODEL = "gemini-3.5-flash-lite"


def _get_client_and_model() -> tuple[genai.Client, str]:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in .env")
    model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
    client = genai.Client(api_key=api_key)
    return client, model


def answer_question(query: str, retrieved_chunks: list[dict[str, Any]]) -> dict[str, Any]:
    """Answer strictly from retrieved_chunks and return answer + source page numbers."""
    if not retrieved_chunks:
        return {"answer": NOT_IN_NOTES_MSG, "pages": []}

    context_blocks = []
    pages_seen: list[int] = []
    for chunk in retrieved_chunks:
        page = chunk.get("page")
        if page is not None and page not in pages_seen:
            pages_seen.append(page)
        context_blocks.append(f"[Page {page}]: {chunk.get('text', '')}")

    context_text = "\n\n".join(context_blocks)
    prompt = (
        "You are a strict study assistant. Answer the user's question using ONLY "
        "the provided context from their uploaded notes. Do not use any external knowledge.\n"
        f'If the answer is not explicitly present in the context, respond with exact text: "{NOT_IN_NOTES_MSG}"\n\n'
        f"Context:\n{context_text}\n\n"
        f"Question: {query}\n"
        "Answer:"
    )

    client, model = _get_client_and_model()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
    )
    answer_text = (response.text or "").strip()

    if not answer_text or NOT_IN_NOTES_MSG in answer_text:
        return {"answer": NOT_IN_NOTES_MSG, "pages": []}

    return {"answer": answer_text, "pages": sorted(pages_seen)}


def generate_summary(full_text: str) -> str:
    """Return a clean, structured bullet-point summary of the uploaded notes."""
    if not full_text.strip():
        return "No text available to summarize."

    prompt = (
        "Summarize the following study notes into a clean, well-structured bullet-point "
        "summary grouped by key topics or sections. Keep it concise, accurate, and easy to review.\n\n"
        f"Notes:\n{full_text[:30000]}"
    )

    client, model = _get_client_and_model()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
    )
    return (response.text or "").strip()


def generate_quiz(full_text: str, num_questions: int = 5) -> list[dict[str, Any]]:
    """Return a list of MCQs with question, options (4), correct_answer, and topic."""
    if not full_text.strip():
        return []

    prompt = (
        f"Generate {num_questions} multiple-choice questions (MCQs) based ONLY on the following study notes. "
        "Return a valid JSON array of objects. Each object must have:\n"
        '- "question": string\n'
        '- "options": list of exactly 4 distinct answer strings\n'
        '- "correct_answer": string (must exactly match one of the 4 options)\n'
        '- "topic": short string naming the topic/concept tested\n\n'
        f"Notes:\n{full_text[:30000]}"
    )

    client, model = _get_client_and_model()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        ),
    )

    raw_text = (response.text or "").strip()
    data = json.loads(raw_text)
    if not isinstance(data, list):
        raise ValueError("Quiz output is not a JSON list.")
    return data
