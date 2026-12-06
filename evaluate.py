
import csv
import json
import urllib.request
import urllib.error
from pathlib import Path

BASE = "http://127.0.0.1:8000"
BASE_DIR = Path(__file__).resolve().parent

EXPECTED = {
    "1": "correct",
    "2": "correct",
    "3": "correct",
    "4": "correct",
    "5": "correct",
    "6": "correct",
    "7": "correct",
    "8": "correct",
    "9": "correct",
    "10": "correct",
    "11": "correct",
    "12": "correct",
    "13": "correct_refusal",
    "14": "correct_refusal",
    "15": "correct_refusal",
}

REFUSAL = "The policy documents do not contain information about this."

rows = []

with open(BASE_DIR / "test_questions.csv", newline="", encoding="utf-8") as file:
    questions = list(csv.DictReader(file))

for item in questions:
    question_id = item["id"]
    question = item["question"]

    body = json.dumps({"question": question}).encode("utf-8")

    request = urllib.request.Request(
        BASE + "/ask",
        data=body,
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(request, timeout=55) as response:
            result = json.loads(response.read().decode("utf-8"))

        answered = result.get("answered")
        answer = result.get("answer", "")
        citations = result.get("citations", [])

        expected_answered = EXPECTED[question_id] == "correct"

        if answered != expected_answered:
            outcome = (
                "wrong_refusal"
                if expected_answered
                else "missed_refusal"
            )

        elif not expected_answered:
            outcome = (
                "correct_refusal"
                if answer == REFUSAL and not citations
                else "incorrect"
            )

        elif not answer.strip() or not citations:
            outcome = "incorrect"

        else:
            outcome = "partially_correct"

        citation_text = ";".join(
            f'{citation["doc_id"]}#{citation["section"]}'
            for citation in citations
        )

        rows.append({
            "id": question_id,
            "question": question,
            "answered": str(answered).lower(),
            "answer": answer,
            "citations": citation_text,
            "outcome": outcome,
            "notes": "Requires human review of answer and citation accuracy."
        })

    except Exception as error:
        rows.append({
            "id": question_id,
            "question": question,
            "answered": "",
            "answer": f"REQUEST FAILED: {error}",
            "citations": "",
            "outcome": "incorrect",
            "notes": "API request failed."
        })

with open(BASE_DIR / "results.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "id",
            "question",
            "answered",
            "answer",
            "citations",
            "outcome",
            "notes",
        ],
    )

    writer.writeheader()
    writer.writerows(rows)

correct = sum(row["outcome"] == "correct" for row in rows)
partial = sum(row["outcome"] == "partially_correct" for row in rows)
refused = sum(row["outcome"] == "correct_refusal" for row in rows)
failures = len(rows) - correct - partial - refused

print(f"Completed {len(rows)} questions.")
print(f"Correct answers: {correct}")
print(f"Partially correct answers: {partial}")
print(f"Correct refusals: {refused}")
print(f"Failures: {failures}")
print("Review results.csv manually before submission.")
