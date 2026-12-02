import streamlit as st
import pandas as pd
from pathlib import Path
from evaluation import load_knowledge_base, load_test_set, answer_question, run_evaluation, summarize_results

st.set_page_config(page_title="RAG Evaluation Lab", page_icon="🧪", layout="wide")
st.title("🧪 RAG Evaluation Lab")
st.caption("Ask questions against documents, inspect retrieved evidence, and measure whether answers are grounded.")

if "extra_docs" not in st.session_state: st.session_state.extra_docs=[]
if "threshold" not in st.session_state: st.session_state.threshold=0.10
base_docs=load_knowledge_base()
docs=base_docs+st.session_state.extra_docs

with st.sidebar:
    st.header("Knowledge base")
    st.write(f"**{len(docs)}** documents loaded")
    st.slider("Evidence threshold",0.0,0.60,step=0.01,key="threshold",help="Improved mode abstains if the best retrieval score is below this value.")
    uploads=st.file_uploader("Add documents (.txt, .md, .pdf)",type=["txt","md","pdf"],accept_multiple_files=True)
    if st.button("Load uploaded documents",use_container_width=True):
        added=[]
        for file in uploads or []:
            try:
                if file.name.lower().endswith(".pdf"):
                    from pypdf import PdfReader
                    import io
                    reader=PdfReader(io.BytesIO(file.getvalue()))
                    text="\n\n".join(page.extract_text() or "" for page in reader.pages)
                else: text=file.getvalue().decode("utf-8",errors="ignore")
                if text.strip(): added.append({"source":file.name,"text":text})
            except Exception as e: st.error(f"Could not read {file.name}: {e}")
        st.session_state.extra_docs.extend(added)
        st.success(f"Loaded {len(added)} document(s).")
        st.rerun()
    if st.session_state.extra_docs and st.button("Remove uploaded documents",use_container_width=True):
        st.session_state.extra_docs=[]; st.rerun()
    st.info("Local teaching app. No API key or external LLM is used. Answers are extractive: they quote the most relevant sentence from the source.")

tab_ask,tab_eval,tab_docs=st.tabs(["💬 Ask & inspect","📊 Evaluate test set","📚 Documents"])

with tab_ask:
    st.subheader("Ask your own question")
    question=st.text_input("Question",placeholder="e.g. Who can access Finance documents?",key="custom_question")
    c1,c2=st.columns(2)
    with c1:
        if st.button("Run baseline",type="secondary",use_container_width=True,disabled=not question.strip()):
            st.session_state.ask_mode="before"
    with c2:
        if st.button("Run improved system",type="primary",use_container_width=True,disabled=not question.strip()):
            st.session_state.ask_mode="after"
    if question.strip() and st.session_state.get("ask_mode"):
        improved=st.session_state.ask_mode=="after"
        result=answer_question(question,docs,improved,st.session_state.threshold)
        st.markdown("#### Baseline: always answers with the top match" if not improved else "#### Improved: evidence-gated answering")
        if result["abstained"]: st.warning(result["answer"])
        else: st.success(result["answer"])
        m1,m2,m3=st.columns(3)
        m1.metric("Top retrieval score",f"{result['confidence']:.3f}")
        m2.metric("Evidence threshold",f"{st.session_state.threshold:.2f}")
        m3.metric("Decision","Abstain" if result["abstained"] else "Answer")
        st.markdown("#### Retrieved evidence")
        if result["results"]:
            for i,item in enumerate(result["results"],1):
                with st.expander(f"{i}. {item['source']} · chunk {item['chunk_id']} · score {item['score']:.3f}",expanded=(i==1)):
                    st.write(item["text"])
        else: st.info("No documents or no usable query were provided.")
    st.caption("Try a question whose answer is not in the documents, such as: 'What is the approved cloud provider?' Compare the two modes.")

with tab_eval:
    st.subheader("Run the labelled evaluation set")
    tests=load_test_set()
    st.write(f"The bundled test set contains **{len(tests)}** labelled questions. Evaluation runs against the documents currently loaded above.")
    if st.button("Run evaluation now",type="primary"):
        st.session_state.eval_outputs=run_evaluation(docs,tests,st.session_state.threshold)
    if "eval_outputs" in st.session_state:
        outputs=st.session_state.eval_outputs
        before=summarize_results(outputs["before"]); after=summarize_results(outputs["after"])
        specs=[("Retrieval accuracy","retrieval_accuracy"),("Answer quality","answer_quality"),("Grounded answer rate","grounded_answer_rate"),("Unsupported claim rate","unsupported_claim_rate"),("Correct abstention rate","correct_abstention_rate")]
        cols=st.columns(5)
        for col,(label,key) in zip(cols,specs):
            col.metric(label,f"{after[key]:.1f}%",delta=f"{after[key]-before[key]:+.1f} pp",delta_color="inverse" if key=="unsupported_claim_rate" else "normal")
        comparison=pd.DataFrame([{"Metric":label,"Baseline":f"{before[key]:.1f}%","Improved":f"{after[key]:.1f}%"} for label,key in specs])
        st.dataframe(comparison,use_container_width=True,hide_index=True)
        mode=st.radio("Inspect run",["Baseline","Improved"],horizontal=True)
        rows=outputs["before"] if mode=="Baseline" else outputs["after"]
        st.dataframe(pd.DataFrame([{ "ID":r["id"],"Question":r["question"],"Answer":r["answer"],"Expected source":r["expected_source"],"Retrieved source":r["retrieved_source"],"Correct":r["answer_correct"],"Abstained":r["abstained"],"Score":round(r["retrieval_score"],3)} for r in rows]),use_container_width=True,hide_index=True)
        selected=st.selectbox("Inspect evidence for a test question",[r["id"] for r in rows])
        detail=next(r for r in rows if r["id"]==selected)
        st.markdown(f"**Question:** {detail['question']}")
        st.markdown(f"**Answer:** {detail['answer']}")
        st.markdown(f"**Retrieved evidence:** {detail['evidence'] or 'No evidence retrieved.'}")
        st.download_button("Download evaluation results (CSV)",pd.DataFrame(rows).to_csv(index=False).encode("utf-8"),file_name=f"rag_evaluation_{mode.lower()}.csv",mime="text/csv")
    with st.expander("Metric definitions and limitations"):
        st.markdown("""
        - **Retrieval accuracy:** answerable test questions where the top retrieved document matches the labelled source.
        - **Answer quality:** percentage of test cases where the expected concepts appear in the answer, or an unanswerable question is correctly refused.
        - **Grounded answer rate:** answered cases whose extracted answer passes the lexical evidence check.
        - **Unsupported claim rate:** claims flagged by that lexical check divided by claims checked.
        - **Correct abstention rate:** unanswerable questions for which the improved system refuses to guess.

        This is a small teaching benchmark. It uses TF-IDF lexical retrieval and extractive sentence selection, not a generative LLM or semantic judge. Lexical checks can miss paraphrases. Results depend on the bundled six-question test set and selected evidence threshold.
        """)

with tab_docs:
    st.subheader("Loaded documents")
    for doc in docs:
        with st.expander(doc["source"]): st.write(doc["text"])
    st.subheader("Bundled test questions")
    st.dataframe(pd.DataFrame([{ "ID":x["id"],"Question":x["question"],"Expected source":x["expected_source"],"Answerable":x["answerable"]} for x in load_test_set()]),use_container_width=True,hide_index=True)
