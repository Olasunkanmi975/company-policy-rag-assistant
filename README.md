# Company Policy Q&A Assistant

A Retrieval-Augmented Generation (RAG) application that answers employee questions using the fictional Kestrel Nova Ltd company policy documents.

The application retrieves relevant policy sections, generates answers using Gemini, and provides citations containing the source document, section number, and exact quotation.

## Features

- Loads and processes Markdown company policy documents.
- Splits documents into numbered policy sections while preserving their source information.
- Generates text embeddings using Sentence Transformers.
- Stores and retrieves policy sections using ChromaDB.
- Uses Google Gemini to generate answers grounded in retrieved policy evidence.
- Provides exact source quotations with every supported answer.
- Refuses questions when the supplied policies do not contain the required information.
- Supports questions requiring information from multiple policy documents.
- Exposes REST API endpoints using FastAPI.
- Includes automated tests and a 15-question evaluation dataset.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | REST API framework |
| Sentence Transformers | Text embedding generation |
| ChromaDB | Vector database and semantic retrieval |
| Google Gemini | Grounded answer generation |
| Pydantic | Request validation |
| Pytest | Automated testing |

## Project Structure

```text
company-policy-assistant/
│
├── app/
│   ├── __init__.py
│   ├── document_loader.py
│   ├── vector_store.py
│   ├── rag_answering.py
│   └── main.py
│
├── policies/
│   └── (10 company policy documents)
│
├── tests/
│   └── test_api.py
│
├── chroma_db/
│   └── (locally generated vector database)
│
├── .env.example
├── .gitignore
├── build_index.py
├── evaluate.py
├── requirements.txt
├── results.csv
├── run.py
└── test_questions.csv
```

## How the System Works

The application follows a Retrieval-Augmented Generation (RAG) workflow:

1. **Document loading:** Reads the supplied Markdown policy documents.
2. **Document processing:** Extracts numbered sections while preserving document IDs and section numbers.
3. **Embedding generation:** Converts policy sections into numerical vector representations using Sentence Transformers.
4. **Vector storage:** Stores the embeddings and metadata in ChromaDB.
5. **Retrieval:** Converts the user's question into an embedding and retrieves relevant policy sections using semantic similarity.
6. **Answer generation:** Sends the question and retrieved policy evidence to Gemini.
7. **Citation validation:** Checks that returned citations refer to retrieved sections and contain exact quotations from the source.
8. **Response:** Returns the answer with citations or refuses when the evidence does not support an answer.

## Requirements

- Python 3.10 or later
- pip
- Google Gemini API key
- Internet connection for Gemini API access and initial embedding model download

## Installation and Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd company-policy-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Add your Gemini API key to `.env`:

```dotenv
PORT=8000
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace the placeholder with your actual API key. Never commit `.env` or expose your API key.

### 6. Build the vector database

```bash
python build_index.py
```

This processes the policy documents, generates embeddings and indexes the policy sections in ChromaDB.

### 7. Start the application

```bash
python run.py
```

The API runs on port 8000 by default.

To change the port, configure the `PORT` environment variable.

## API Documentation

Interactive API documentation is available at:

`http://localhost:8000/docs`

### GET /health

Checks whether the API is running.

Response:

```json
{
  "status": "ok"
}
```

### POST /ask

Accepts an employee policy question.

Request:

```json
{
  "question": "How much paternity leave do I get?"
}
```

Example answered response:

```json
{
  "question": "How much paternity leave do I get?",
  "answered": true,
  "answer": "The policy answer is provided here.",
  "citations": [
    {
      "doc_id": "08_parental_leave_policy",
      "section": "2",
      "quote": "Exact quotation from the policy document."
    }
  ]
}
```

For unsupported questions, the API returns:

```json
{
  "question": "What is the employee stock option vesting schedule?",
  "answered": false,
  "answer": "The policy documents do not contain information about this.",
  "citations": []
}
```

Questions must be non-empty strings containing between 1 and 1000 characters.

## Testing

Run the automated test suite:

```bash
python -m pytest -q
```

## Evaluation

The project includes 15 official assessment questions in `test_questions.csv`.

To evaluate the running application:

```bash
python evaluate.py
```

The evaluation script generates `results.csv`, recording the API responses, citations, and preliminary outcome classifications.

The final results were manually reviewed against the supplied policy documents.

### Final Human-Reviewed Results

| Outcome | Questions | Count |
|---|---|---:|
| Correct answers | 1–12 | 12 |
| Correct refusals | 13–15 | 3 |
| Incorrect outcomes | — | 0 |
| Total evaluated | 1–15 | 15 |

The results represent manual review of the 15 assessment questions, not an independently measured model accuracy score.

**Note:** Running `evaluate.py` again regenerates the preliminary outcome classifications. Review the results before treating them as final.

## Security

- API keys are loaded through environment variables.
- `.env` is excluded from Git using `.gitignore`.
- `.env.example` contains placeholders only.
- The local ChromaDB database is generated separately and excluded from Git.
- Never commit passwords, API keys or other credentials.

## Known Limitations

- Answer quality depends on the relevance and completeness of retrieved policy sections.
- Gemini API availability and usage quotas can affect response generation.
- Citation validation checks source-document and quotation matching, but does not independently prove that every generated statement is logically entailed by its citations.
- The evaluation dataset contains only 15 assessment questions, so it does not establish performance across all possible employee questions.

## Future Improvements

- Add more policy documents and evaluation questions.
- Improve retrieval using hybrid search and reranking.
- Add stronger automated factual and citation-entailment evaluation.
- Introduce response caching and monitoring.
- Improve handling of temporary LLM provider failures.
