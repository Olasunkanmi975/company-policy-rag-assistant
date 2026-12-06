
import json
import os
import time

from google import genai

from .document_loader import PolicyChunk

REFUSAL = "The policy documents do not contain information about this."


def answer_with_gemini(
    question: str,
    retrieved: list[tuple[PolicyChunk, float]],
):
    if not retrieved:
        return {
            "answered": False,
            "answer": REFUSAL,
            "citations": [],
        }

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite",
    )

    client = genai.Client(api_key=api_key)

    evidence = []

    for chunk, score in retrieved[:8]:
        evidence.append({
            "doc_id": chunk.doc_id,
            "section": chunk.section,
            "heading": chunk.heading,
            "text": chunk.text,
        })

    prompt = f"""
You are a precise company policy assistant for Kestrel Nova Ltd.

STRICT RULES:

1. Answer using ONLY the supplied policy evidence.
2. Never guess, invent, or use outside knowledge.
3. Read ALL supplied evidence before deciding whether a question
   can be answered.
4. A question may require information from MULTIPLE policy
   documents. Combine relevant sections when necessary.
5. If every part of the question is supported by the evidence,
   answer all parts.
6. If only part of the question is supported, clearly explain
   what is supported and what is not established.
7. Do not refuse when the supplied evidence clearly answers
   the question.
8. If the evidence does not support any useful answer, refuse
   using this exact response:
   "{REFUSAL}"
9. Every factual claim must have a citation.
10. Every citation must contain the exact document ID,
    section number, and an exact quotation.
11. Never cite a document or section that was not supplied.
12. When a question gives numerical values and asks for a
    calculation, calculate the result using the supplied
    policy evidence and the values in the question.
    Show the calculated amount clearly. Do not stop at
    stating the percentage.

Return valid JSON only.

Required response format:

{{
    "answered": true,
    "answer": "Your answer here",
    "citations": [
        {{
            "doc_id": "document_name",
            "section": "section_number",
            "quote": "Exact source quotation"
        }}
    ]
}}

For unsupported questions:

{{
    "answered": false,
    "answer": "{REFUSAL}",
    "citations": []
}}

QUESTION:
{question}

POLICY EVIDENCE:
{json.dumps(evidence, ensure_ascii=False, indent=2)}
"""

    # Retry temporary Gemini service errors.
    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config={
                    "temperature": 0.1,
                    "response_mime_type": "application/json",
                },
            )
            break

        except Exception as exc:
            error_message = str(exc).upper()

            temporary_error = any(
                marker in error_message
                for marker in [
                    "503",
                    "UNAVAILABLE",
                    "429",
                    "RESOURCE_EXHAUSTED",
                    "500",
                    "INTERNAL",
                ]
            )

            if not temporary_error or attempt == 2:
                raise

            wait_seconds = 2 ** attempt

            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {wait_seconds} seconds..."
            )

            time.sleep(wait_seconds)

    if response is None or not response.text:
        return {
            "answered": False,
            "answer": REFUSAL,
            "citations": [],
        }

    print("\nGEMINI RAW RESPONSE:")
    print(response.text)

    try:
        result = json.loads(response.text)
    except (json.JSONDecodeError, TypeError):
        return {
            "answered": False,
            "answer": REFUSAL,
            "citations": [],
        }

    if result.get("answered") is not True:
        return {
            "answered": False,
            "answer": REFUSAL,
            "citations": [],
        }

    answer = result.get("answer")
    citations = result.get("citations")

    if not isinstance(answer, str) or not answer.strip():
        return {
            "answered": False,
            "answer": REFUSAL,
            "citations": [],
        }

    if not isinstance(citations, list) or not citations:
        return {
            "answered": False,
            "answer": REFUSAL,
            "citations": [],
        }

    retrieved_sections = {
        (chunk.doc_id, chunk.section): chunk
        for chunk, score in retrieved
    }

    validated_citations = []

    for item in citations:
        if not isinstance(item, dict):
            return {
                "answered": False,
                "answer": REFUSAL,
                "citations": [],
            }

        doc_id = item.get("doc_id")
        section = str(item.get("section", ""))
        quote = item.get("quote")

        if not all(
            isinstance(value, str) and value.strip()
            for value in (doc_id, section, quote)
        ):
            return {
                "answered": False,
                "answer": REFUSAL,
                "citations": [],
            }

        source_chunk = retrieved_sections.get((doc_id, section))

        if source_chunk is None or quote not in source_chunk.text:
            return {
                "answered": False,
                "answer": REFUSAL,
                "citations": [],
            }

        citation = {
            "doc_id": doc_id,
            "section": section,
            "quote": quote,
        }
        if citation not in validated_citations:
           validated_citations.append(citation)

    return {
        "answered": True,
        "answer": answer.strip(),
        "citations": validated_citations,
    }
