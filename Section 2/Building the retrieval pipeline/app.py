import streamlit as st
from rag_pipeline import build_index, answer_question, load_uploaded_files, load_sample_documents

st.set_page_config(page_title="Document Q&A — Mini RAG", page_icon="📚", layout="wide")
st.title("📚 Document Q&A — Mini Retrieval Pipeline")
st.caption("Ingest → chunk → retrieve → improve → answer with source references.")

with st.sidebar:
    st.header("Add documents")
    uploads = st.file_uploader("Upload TXT, MD, or PDF", type=["txt", "md", "pdf"], accept_multiple_files=True)
    use_samples = st.checkbox("Include sample documents", value=True)
    st.divider()
    st.header("Retrieval settings")
    chunk_size = st.slider("Chunk size (words)", 30, 120, 60, 5)
    overlap = st.slider("Chunk overlap (words)", 0, 40, 15, 5)
    top_k = st.slider("Number of sources", 1, 5, 2)
    rerank = st.checkbox("Keyword-aware reranking (quality improvement)", value=True)
    use_ollama = st.checkbox("Generate with local Ollama (optional)", value=False)
    model = st.text_input("Ollama model", "llama3.2", disabled=not use_ollama)

docs = (load_sample_documents() if use_samples else []) + (load_uploaded_files(uploads) if uploads else [])
if not docs:
    st.info("Enable sample documents or upload files in the sidebar.")
    st.stop()

chunks, vectorizer, matrix = build_index(docs, chunk_size, overlap)
st.success(f"Indexed {len(docs)} document(s) into {len(chunks)} overlapping chunks.")
question = st.text_input("Ask a question", placeholder="e.g. Who can access Finance documents?")
if question:
    result = answer_question(question, chunks, vectorizer, matrix, top_k, rerank, use_ollama, model)
    st.subheader("Answer")
    st.write(result["answer"])
    st.subheader("Sources")
    for source in result["sources"]:
        with st.expander(f'{source["ref"]} · {source["source"]} · score {source["score"]:.3f}'):
            st.write(source["text"])
    st.caption("References identify retrieved document chunks. Verify important claims against the original file.")

with st.expander("Pipeline walkthrough"):
    st.markdown("1. Ingest TXT/MD/PDF.  2. Split into overlapping chunks.  3. Build a TF-IDF index.  4. Retrieve top-k chunks.  5. Optionally rerank using keyword overlap.  6. Return evidence with source references, or generate with local Ollama.")
