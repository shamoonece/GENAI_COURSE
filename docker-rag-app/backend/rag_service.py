import os
from pathlib import Path
from typing import List

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate

FAISS_DIR = Path(os.getenv("FAISS_DIR", "/app/data/faiss"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
CHAT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

_embeddings = None

def get_embeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _embeddings


def load_vector_store():
    index_file = FAISS_DIR / "index.faiss"
    pkl_file = FAISS_DIR / "index.pkl"
    if index_file.exists() and pkl_file.exists():
        # Only load indexes created by this application's own PDF ingestion pipeline.
        return FAISS.load_local(
            str(FAISS_DIR), get_embeddings(), allow_dangerous_deserialization=True
        )
    return None


def ingest_pdf(pdf_path: str, original_filename: str) -> dict:
    pages = PyPDFLoader(pdf_path).load()
    if not pages:
        raise ValueError("No readable text was found in this PDF.")

    for page in pages:
        page.metadata["source"] = original_filename
        # PyPDFLoader uses zero-based page numbers; expose human-readable numbering.
        page.metadata["page"] = int(page.metadata.get("page", 0)) + 1

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, chunk_overlap=150,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = splitter.split_documents(pages)
    if not chunks:
        raise ValueError("The PDF did not contain extractable text to index.")

    FAISS_DIR.mkdir(parents=True, exist_ok=True)
    store = load_vector_store()
    if store is None:
        store = FAISS.from_documents(chunks, get_embeddings())
    else:
        store.add_documents(chunks)
    store.save_local(str(FAISS_DIR))
    return {"pages": len(pages), "chunks": len(chunks)}


def answer_question(question: str) -> dict:
    store = load_vector_store()
    if store is None:
        raise ValueError("No PDFs have been indexed yet. Upload a PDF first.")

    docs = store.similarity_search(question, k=1)
    if not docs:
        return {"answer": "I couldn't find relevant information in the indexed PDFs.", "sources": []}

    context_parts = []
    sources = []
    seen = set()
    for doc in docs:
        filename = doc.metadata.get("source", "Unknown document")
        page = doc.metadata.get("page", "?")
        context_parts.append(f"[Source: {filename}, page {page}]\n{doc.page_content}")
        key = (filename, page)
        if key not in seen:
            sources.append({"filename": filename, "page": page})
            seen.add(key)

    prompt = ChatPromptTemplate.from_messages([
        # ("system", "You are a helpful assistant answering questions using the supplied PDF context. "
        #            "Use only the context to answer. If the answer is not present, say you cannot find it in the uploaded documents. "
        #            "Do not invent facts. Cite supporting material using [filename, page N]."),
         ("system", "you are a IIT professor, Give detailed answer"),
        ("human", "Question: {question}\n\nPDF context:\n{context}")
    ])
    llm = ChatOpenAI(model=CHAT_MODEL, temperature=0)
    chain = prompt | llm
    response = chain.invoke({"question": question, "context": "\n\n---\n\n".join(context_parts)})
    return {"answer": response.content, "sources": sources}


def get_index_stats() -> dict:
    store = load_vector_store()
    if store is None:
        return {"indexed": False, "vectors": 0}
    return {"indexed": True, "vectors": int(store.index.ntotal)}
