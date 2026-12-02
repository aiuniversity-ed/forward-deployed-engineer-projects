from pathlib import Path
import re
import io
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

STOP_WORDS = {
    "what", "who", "when", "where", "why", "how", "does", "do", "did",
    "is", "are", "was", "were", "the", "a", "an", "to", "for", "of",
    "in", "on", "and", "or", "with", "should", "can", "could", "would",
    "please", "tell", "me", "about", "we", "our", "their", "they"
}

def load_sample_documents():
    folder = Path(__file__).parent / "sample_docs"
    return [{"source": p.name, "text": p.read_text(encoding="utf-8")} for p in sorted(folder.glob("*.txt"))]

def load_uploaded_files(files):
    docs = []
    for f in files:
        raw = f.getvalue()
        if f.name.lower().endswith(".pdf"):
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        else:
            text = raw.decode("utf-8", errors="ignore")
        if text.strip():
            docs.append({"source": f.name, "text": text})
    return docs

def chunk_document(doc, chunk_size=60, overlap=15):
    words = re.findall(r"\S+", doc["text"])
    step = max(1, chunk_size - overlap)
    chunks = []
    for start in range(0, len(words), step):
        part = words[start:start + chunk_size]
        if not part:
            break
        chunks.append({
            "source": doc["source"],
            "chunk_id": len(chunks) + 1,
            "text": " ".join(part)
        })
        if start + chunk_size >= len(words):
            break
    return chunks

def build_index(docs, chunk_size=60, overlap=15):
    chunks = [chunk for doc in docs for chunk in chunk_document(doc, chunk_size, overlap)]
    if not chunks:
        raise ValueError("No readable text was found in the documents.")
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform([c["text"] for c in chunks])
    return chunks, vectorizer, matrix

def content_tokens(text):
    return {
        token for token in re.findall(r"[a-zA-Z0-9_]+", text.lower())
        if len(token) > 1 and token not in STOP_WORDS
    }

def answer_question(question, chunks, vectorizer, matrix, top_k=2, rerank=True,
                    use_ollama=False, model="llama3.2"):
    query_terms = content_tokens(question)
    if not query_terms:
        return {"answer": "Please enter a question containing meaningful search terms.", "sources": []}

    query_vector = vectorizer.transform([question])
    tfidf_scores = cosine_similarity(query_vector, matrix).flatten()

    ranked = []
    for idx, chunk in enumerate(chunks):
        chunk_terms = content_tokens(chunk["text"])
        overlap_terms = query_terms & chunk_terms
        lexical_score = len(overlap_terms) / len(query_terms)
        tfidf_score = float(tfidf_scores[idx])

        # Hybrid teaching score: retain TF-IDF relevance and reward exact query-term coverage.
        final_score = (0.65 * tfidf_score + 0.35 * lexical_score) if rerank else tfidf_score
        ranked.append({
            "score": final_score,
            "tfidf": tfidf_score,
            "lexical": lexical_score,
            "overlap_terms": overlap_terms,
            "chunk": chunk
        })

    ranked.sort(key=lambda item: item["score"], reverse=True)

    # Do not return unrelated chunks just to fill top_k.
    relevant = [
        item for item in ranked
        if item["lexical"] > 0 or item["tfidf"] >= 0.08
    ][:top_k]

    if not relevant:
        return {
            "answer": "I could not find relevant information in the indexed documents. Try different keywords or upload a more relevant document.",
            "sources": []
        }

    sources = []
    contexts = []
    for n, item in enumerate(relevant, start=1):
        chunk = item["chunk"]
        ref = f"S{n}"
        sources.append({
            "ref": f"[{ref}]",
            "source": f'{chunk["source"]} · chunk {chunk["chunk_id"]}',
            "score": item["score"],
            "text": chunk["text"]
        })
        contexts.append(f'[{ref}] Source: {chunk["source"]}, chunk {chunk["chunk_id"]}\n{chunk["text"]}')

    answer = ""
    if use_ollama:
        prompt = (
            "Answer the question using only the context below. "
            "Do not combine unrelated facts. If the context does not answer the question, say so. "
            "Cite claims using the exact source labels, such as [S1].\n\n"
            f"CONTEXT:\n{chr(10).join(contexts)}\n\nQUESTION: {question}\nANSWER:"
        )
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={"model": model, "prompt": prompt, "stream": False},
                timeout=90
            )
            response.raise_for_status()
            answer = response.json().get("response", "").strip()
        except Exception as exc:
            answer = f"Ollama is unavailable ({exc}). Showing the retrieved evidence instead.\n\n"

    if not answer:
        answer = "Most relevant passages found:\n\n" + "\n\n".join(
            f'{source["ref"]} {source["text"]}' for source in sources
        )

    return {"answer": answer, "sources": sources}
