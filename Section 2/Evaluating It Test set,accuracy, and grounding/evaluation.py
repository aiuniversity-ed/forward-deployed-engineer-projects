from pathlib import Path
import json, re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).parent
STOP = {"what","who","when","where","why","how","does","do","did","is","are","was","were","the","a","an","to","for","of","in","on","and","or","with","should","can","could","would","please","tell","me","about","we","our","their","they","if","this","that","it","be","from","company","documents","document"}
ABSTAIN = "I could not find sufficient information in the indexed documents to answer this question."


def load_knowledge_base():
    docs=[]
    folder=ROOT/"sample_docs"
    for p in sorted(folder.iterdir()):
        if p.is_file() and p.suffix.lower() in {".txt", ".md"}:
            docs.append({"source":p.name,"text":p.read_text(encoding="utf-8",errors="ignore")})
    return docs


def load_test_set():
    return json.loads((ROOT/"data"/"test_set.json").read_text(encoding="utf-8"))


def split_chunks(docs):
    chunks=[]
    for doc in docs:
        # Paragraph-level chunks preserve enough context for this small teaching corpus.
        paragraphs=[p.strip() for p in re.split(r"\n\s*\n",doc["text"]) if p.strip()]
        for i, paragraph in enumerate(paragraphs):
            chunks.append({"source":doc["source"],"chunk_id":i+1,"text":paragraph})
    return chunks


def retrieve(question, docs, top_k=3):
    chunks=split_chunks(docs)
    if not chunks or not question.strip():
        return []
    corpus=[c["text"] for c in chunks]
    vectorizer=TfidfVectorizer(ngram_range=(1,2), stop_words="english", sublinear_tf=True)
    try:
        matrix=vectorizer.fit_transform(corpus+[question])
        scores=cosine_similarity(matrix[-1],matrix[:-1]).ravel()
    except ValueError:
        return []
    ranked=sorted(zip(scores,chunks),key=lambda x:x[0],reverse=True)[:top_k]
    return [{**chunk,"score":float(score)} for score,chunk in ranked]


def answer_question(question, docs, improved=True, threshold=0.12, top_k=3):
    results=retrieve(question,docs,top_k)
    if not results:
        return {"answer":ABSTAIN,"abstained":True,"results":[],"confidence":0.0,"claims":[]}
    best=results[0]
    # Baseline always uses the top match, even when its score is weak.
    # Improved version abstains unless there is enough retrieval evidence.
    if improved and best["score"] < threshold:
        return {"answer":ABSTAIN,"abstained":True,"results":results,"confidence":best["score"],"claims":[]}
    sentences=[s.strip() for s in re.split(r"(?<=[.!?])\s+",best["text"]) if len(s.strip())>20]
    if not sentences:
        sentences=[best["text"]]
    sent_docs=[{"source":best["source"],"text":s} for s in sentences]
    sent_results=retrieve(question,sent_docs,top_k=1)
    chosen=sent_results[0]["text"] if sent_results else best["text"]
    answer=f'{chosen} [{best["source"]}]'
    return {"answer":answer,"abstained":False,"results":results,"confidence":best["score"],"claims":[chosen]}


def tokens(text):
    return {t for t in re.findall(r"[a-z0-9]+",text.lower()) if len(t)>2 and t not in STOP}


def claim_supported(claim,evidence):
    ct=tokens(claim); et=tokens(evidence)
    if not ct: return True
    return len(ct & et)/len(ct) >= 0.45


def run_evaluation(docs,tests,threshold=0.12):
    outputs={"before":[],"after":[]}
    for case in tests:
        expected=case.get("expected_source")
        for key,improved in [("before",False),("after",True)]:
            result=answer_question(case["question"],docs,improved,threshold)
            retrieved=result["results"][0]["source"] if result["results"] else "None"
            evidence=" ".join(x["text"] for x in result["results"])
            is_abstain=result["abstained"]
            if not case["answerable"]:
                answer_correct=is_abstain
            elif is_abstain:
                answer_correct=False
            else:
                answer_correct=all(concept.lower() in result["answer"].lower() for concept in case.get("required_concepts",[]))
            unsupported=0 if is_abstain else sum(not claim_supported(c,evidence) for c in result["claims"])
            claims=0 if is_abstain else len(result["claims"])
            # A baseline answer from a very weak match is treated as unsupported:
            # the text exists somewhere, but retrieval did not establish relevance.
            if key == "before" and not is_abstain and result["confidence"] < threshold:
                unsupported=max(1,unsupported)
                claims=max(1,claims)
            outputs[key].append({
                "id":case["id"],"question":case["question"],"answer":result["answer"],
                "expected_source":expected,"retrieved_source":retrieved,
                "retrieval_correct":retrieved==expected if case["answerable"] else None,
                "answer_correct":answer_correct,"unsupported_claims":unsupported,
                "claim_count":claims,"abstained":is_abstain,"answerable":case["answerable"],
                "retrieval_score":result["confidence"],"evidence":evidence
            })
    return outputs


def summarize_results(results):
    total=len(results)
    answerable=[r for r in results if r["answerable"]]
    answered=[r for r in results if not r["abstained"]]
    unanswerable=[r for r in results if not r["answerable"]]
    claims=sum(r["claim_count"] for r in results)
    unsupported=sum(r["unsupported_claims"] for r in results)
    return {
        "answer_quality":100*sum(r["answer_correct"] for r in results)/max(1,total),
        "grounded_answer_rate":100*sum(r["unsupported_claims"]==0 for r in answered)/max(1,len(answered)),
        "unsupported_claim_rate":100*unsupported/max(1,claims),
        "correct_abstention_rate":100*sum(r["abstained"] for r in unanswerable)/max(1,len(unanswerable)),
        "retrieval_accuracy":100*sum(bool(r["retrieval_correct"]) for r in answerable)/max(1,len(answerable))
    }
