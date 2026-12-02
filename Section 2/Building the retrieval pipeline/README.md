# Lecture 2.3 — Mini Retrieval Pipeline

A compact runnable project for a 20-minute live code-along.

## Features
- Ingest TXT, Markdown, and PDF files.
- Split documents into overlapping chunks.
- Build an in-memory TF-IDF index.
- Retrieve top-k relevant chunks.
- Improve ranking with keyword-aware reranking.
- Return evidence with source references such as [S1].
- Optionally generate grounded answers using local Ollama.

The default mode runs without an API key or LLM. It returns retrieved evidence with references, keeping the live demo reliable.

## Run

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit.

## Optional Ollama generation

```bash
ollama pull llama3.2
```

Start Ollama, enable "Generate with local Ollama" in the sidebar, and keep the model name as `llama3.2`. The prompt instructs the model to answer only from retrieved context and cite source labels. Check citations against the original source.

## 20-minute teaching sequence
1. 0–3 min: Run the app and explain ingest → retrieve → answer.
2. 3–6 min: Inspect document loading.
3. 6–9 min: Inspect overlapping chunking.
4. 9–12 min: Build the TF-IDF index and retrieve top-k chunks.
5. 12–15 min: Compare baseline ranking with keyword-aware reranking.
6. 15–18 min: Show answers and source references; optionally enable Ollama.
7. 18–20 min: Ask an unsupported question and discuss limitations.

## Quality improvement
Baseline: TF-IDF cosine similarity.
Improvement: combine similarity with lexical overlap:

`score = 0.8 * tfidf_similarity + 0.2 * keyword_overlap`

The weights are illustrative; tune them on representative questions. This is a small teaching reranker, not a production-grade ranking model.

## Limitations
- TF-IDF is a lightweight lexical representation, not a neural embedding model.
- The index is rebuilt in memory each run.
- Scanned PDFs need OCR; this project extracts selectable PDF text.
- Production systems need permission-aware retrieval, evaluation, monitoring, secure storage, and robust failure handling.
