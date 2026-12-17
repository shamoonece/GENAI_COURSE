
import os
import json
import shutil
import tempfile

import streamlit as st

from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


# ==================================================
# 1. CONFIGURATION
# ==================================================

load_dotenv()

st.set_page_config(
    page_title="Multi-PDF RAG Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Multi-PDF RAG Assistant")

st.caption(
    "Upload multiple PDFs, build a local FAISS "
    "knowledge base and ask questions across documents."
)

# Application settings

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

LLM_MODEL = "gpt-4o-mini"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
RETRIEVER_K = 5

FAISS_FOLDER = "faiss_index"
MANIFEST_FILE = os.path.join(
    FAISS_FOLDER, "manifest.json"
)


# ==================================================
# 2. SESSION STATE
# ==================================================

if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if "indexed_files" not in st.session_state:
    st.session_state.indexed_files = []

if "chunk_count" not in st.session_state:
    st.session_state.chunk_count = 0

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ==================================================
# 3. HUGGING FACE EMBEDDING MODEL
# ==================================================

@st.cache_resource
def load_embedding_model():

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,

        model_kwargs={
            "device": "cpu"
        },

        encode_kwargs={
            "normalize_embeddings": True
        }
    )

    return embeddings


# ==================================================
# 4. OPENAI LLM
# ==================================================

def get_llm():

    api_key = (
        os.getenv("OPENAI_API_KEY")
        or os.getenv("OPENAI_API")
    )

    if not api_key:

        raise ValueError(
            "OpenAI API key not found. "
            "Configure OPENAI_API_KEY in .env"
        )

    return ChatOpenAI(
        model=LLM_MODEL,
        temperature=0,
        api_key=api_key
    )


# ==================================================
# 5. LOAD EXISTING LOCAL FAISS DATABASE
# ==================================================

def load_local_database():

    if not os.path.exists(
        os.path.join(FAISS_FOLDER, "index.faiss")
    ):
        return

    try:

        embeddings = load_embedding_model()

        vector_store = FAISS.load_local(
            FAISS_FOLDER,
            embeddings,
            allow_dangerous_deserialization=True
        )

        st.session_state.vector_store = vector_store

        st.session_state.chunk_count = (
            vector_store.index.ntotal
        )

        if os.path.exists(MANIFEST_FILE):

            with open(
                MANIFEST_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                manifest = json.load(file)

            st.session_state.indexed_files = (
                manifest.get("indexed_files", [])
            )

        st.session_state.chat_history = []

    except Exception as error:

        st.error(
            f"Unable to load local FAISS database: {error}"
        )


# Load existing index only once per Streamlit session
if (
    st.session_state.vector_store is None
    and os.path.exists(
        os.path.join(FAISS_FOLDER, "index.faiss")
    )
):
    load_local_database()


# ==================================================
# 6. EXTRACT TEXT FROM MULTIPLE PDF DOCUMENTS
# ==================================================

def extract_pdf_documents(uploaded_files):

    all_documents = []

    failed_files = []

    for uploaded_file in uploaded_files:

        temp_path = None

        try:

            # Save uploaded PDF temporarily

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as temp_file:

                temp_file.write(
                    uploaded_file.getvalue()
                )

                temp_path = temp_file.name

            # Extract PDF pages

            loader = PyPDFLoader(temp_path)

            pages = loader.load()

            # Attach original filename and page number

            for page in pages:

                page.metadata["source"] = (
                    uploaded_file.name
                )

                # Convert zero-based page to
                # human-readable page numbering

                page.metadata["page"] = (
                    int(page.metadata.get("page", 0)) + 1
                )

            if pages:

                all_documents.extend(pages)

            else:

                failed_files.append(
                    uploaded_file.name
                    + ": No readable pages"
                )

        except Exception as error:

            failed_files.append(
                uploaded_file.name
                + ": "
                + str(error)
            )

        finally:

            if temp_path and os.path.exists(temp_path):

                os.remove(temp_path)

    return all_documents, failed_files


# ==================================================
# 7. SPLIT DOCUMENTS INTO CHUNKS
# ==================================================

def split_documents(documents):

    text_splitter = RecursiveCharacterTextSplitter(

        chunk_size=CHUNK_SIZE,

        chunk_overlap=CHUNK_OVERLAP,

        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    chunks = text_splitter.split_documents(
        documents
    )

    return chunks


# ==================================================
# 8. BUILD LOCAL FAISS VECTOR DATABASE
# ==================================================

def build_vector_database(uploaded_files):

    # Step 1: Extract PDF content

    with st.spinner("Extracting PDF content..."):

        documents, failed_files = (
            extract_pdf_documents(uploaded_files)
        )

    if not documents:

        raise ValueError(
            "No readable PDF content found."
        )

    # Step 2: Chunk all documents together

    with st.spinner("Creating document chunks..."):

        chunks = split_documents(documents)

    if not chunks:

        raise ValueError(
            "No text chunks generated."
        )

    # Step 3: Load Hugging Face embeddings

    with st.spinner("Loading embedding model..."):

        embeddings = load_embedding_model()

    # Step 4: Create ONE FAISS index

    with st.spinner(
        f"Generating embeddings for {len(chunks)} chunks..."
    ):

        vector_store = FAISS.from_documents(
            documents=chunks,
            embedding=embeddings
        )

    # Step 5: Save FAISS database locally

    with st.spinner("Saving FAISS database locally..."):

        # Replace previous database after
        # successfully building the new index

        os.makedirs(
            FAISS_FOLDER,
            exist_ok=True
        )

        vector_store.save_local(
            FAISS_FOLDER
        )

        # Save database information

        successful_files = [
            file.name
            for file in uploaded_files
            if not any(
                failure.startswith(file.name + ":")
                for failure in failed_files
            )
        ]

        manifest = {

            "indexed_files": successful_files,

            "chunk_count": len(chunks),

            "embedding_model": EMBEDDING_MODEL,

            "chunk_size": CHUNK_SIZE,

            "chunk_overlap": CHUNK_OVERLAP
        }

        with open(
            MANIFEST_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                manifest,
                file,
                indent=4
            )

    return (
        vector_store,
        chunks,
        successful_files,
        failed_files
    )


# ==================================================
# 9. RETRIEVE DOCUMENTS AND GENERATE ANSWERS
# ==================================================

def answer_question(question):

    vector_store = st.session_state.vector_store

    if vector_store is None:

        raise ValueError(
            "Build the knowledge base first."
        )

    # Retrieve relevant chunks from all PDFs

    retrieved_docs = vector_store.similarity_search(
        question,
        k=RETRIEVER_K
    )

    if not retrieved_docs:

        return (
            "No relevant information found in "
            "the uploaded documents."
        ), []

    # Prepare context and source metadata

    context_parts = []

    sources = []

    for index, doc in enumerate(
        retrieved_docs,
        start=1
    ):

        filename = doc.metadata.get(
            "source",
            "Unknown file"
        )

        page_number = doc.metadata.get(
            "page",
            "Unknown"
        )

        source_label = f"Source {index}"

        context_parts.append(

            f"[{source_label}]\n"

            f"Filename: {filename}\n"

            f"Page: {page_number}\n"

            f"Content:\n{doc.page_content}"

        )

        sources.append({

            "label": source_label,

            "file": filename,

            "page": page_number,

            "content": doc.page_content

        })

    context = "\n\n".join(context_parts)

    # Initialize OpenAI

    llm = get_llm()

    # RAG prompt

    prompt = ChatPromptTemplate.from_messages([

        (
            "system",

            """
            You are an intelligent document-based
            Retrieval Augmented Generation assistant.

            Answer questions using ONLY the supplied
            document context.

            IMPORTANT RULES:

            1. Never invent information.

            2. If the answer is unavailable in the
               documents, clearly state that.

            3. Cite every factual claim using the
               provided source labels.

               Example: [Source 1]

            4. When combining information from
               different PDFs, cite all relevant sources.

            5. If documents contradict each other,
               explain the differences and cite both.

            6. Do not invent filenames or page numbers.

            7. Keep answers clear and structured.

            DOCUMENT CONTEXT:

            {context}
            """
        ),

        (
            "human",

            "{question}"
        )

    ])

    # Execute RAG chain

    rag_chain = prompt | llm

    response = rag_chain.invoke({

        "context": context,

        "question": question

    })

    return response.content, sources


# ==================================================
# 10. SIDEBAR - UPLOAD AND INDEX DOCUMENTS
# ==================================================

with st.sidebar:

    st.header("📂 Upload PDF Documents")

    uploaded_files = st.file_uploader(

        "Select multiple PDF files",

        type=["pdf"],

        accept_multiple_files=True

    )

    if uploaded_files:

        st.write(
            f"Selected PDFs: {len(uploaded_files)}"
        )

        for uploaded_file in uploaded_files:

            st.write(
                f"📄 {uploaded_file.name}"
            )

    build_button = st.button(

        "🚀 Build Knowledge Base",

        type="primary",

        use_container_width=True,

        disabled=not uploaded_files

    )

    if build_button:

        try:

            (
                new_store,
                chunks,
                successful_files,
                failed_files
            ) = build_vector_database(uploaded_files)

            # Update session state

            st.session_state.vector_store = new_store

            st.session_state.chunk_count = len(chunks)

            st.session_state.indexed_files = successful_files

            st.session_state.chat_history = []

            st.success(
                "Knowledge base built successfully!"
            )

            st.metric(
                "Total chunks indexed",
                len(chunks)
            )

            st.metric(
                "PDF files indexed",
                len(successful_files)
            )

            if failed_files:

                st.warning("Some PDFs failed to process:")

                for failure in failed_files:

                    st.write(f"⚠️ {failure}")

        except Exception as error:

            st.error(
                f"Knowledge base creation failed: {error}"
            )

    st.divider()

    # Database status

    st.subheader("📊 FAISS Database Status")

    if st.session_state.vector_store is not None:

        st.success("FAISS database ready")

        st.metric(
            "Indexed PDFs",
            len(st.session_state.indexed_files)
        )

        st.metric(
            "Indexed chunks",
            st.session_state.chunk_count
        )

        st.caption(
            f"Local path: {FAISS_FOLDER}/"
        )

        with st.expander("View indexed PDFs"):

            for filename in st.session_state.indexed_files:

                st.write(f"📄 {filename}")

    else:

        st.info(
            "No FAISS database loaded. Upload PDFs to begin."
        )

    st.divider()

    # Clear database

    if st.button(
        "🗑️ Clear Knowledge Base",
        use_container_width=True
    ):

        st.session_state.vector_store = None

        st.session_state.indexed_files = []

        st.session_state.chunk_count = 0

        st.session_state.chat_history = []

        # Delete locally saved FAISS database

        if os.path.exists(FAISS_FOLDER):

            shutil.rmtree(FAISS_FOLDER)

        st.success(
            "Local FAISS database deleted."
        )

        st.rerun()


# ==================================================
# 11. MAIN CHAT INTERFACE
# ==================================================

st.header("💬 Ask Questions Across Your PDFs")

if st.session_state.vector_store is None:

    st.info(
        "Upload multiple PDFs from the sidebar "
        "and click Build Knowledge Base."
    )

else:

    st.success(

        f"Knowledge base ready! "
        f"Searching across "
        f"{len(st.session_state.indexed_files)} PDFs "
        f"and {st.session_state.chunk_count} chunks."

    )

    # Display conversation history

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.markdown(
                message["content"]
            )

            if message.get("sources"):

                with st.expander(
                    "📚 View answer sources"
                ):

                    for source in message["sources"]:

                        st.markdown(
                            f"**{source['label']}**"
                        )

                        st.write(
                            f"📄 File: {source['file']}"
                        )

                        st.write(
                            f"📑 Page: {source['page']}"
                        )

                        st.divider()

    # User question input

    question = st.chat_input(
        "Ask a question across all uploaded PDFs..."
    )

    if question:

        st.session_state.chat_history.append({

            "role": "user",

            "content": question

        })

        with st.chat_message("user"):

            st.markdown(question)

        # Generate response

        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "Searching FAISS and generating answer..."
                ):

                    answer, sources = answer_question(
                        question
                    )

                st.markdown(answer)

                # Display source details

                if sources:

                    with st.expander(
                        "📚 Sources used for this answer",
                        expanded=True
                    ):

                        for source in sources:

                            st.markdown(
                                f"**{source['label']}**"
                            )

                            st.write(
                                f"📄 Filename: {source['file']}"
                            )

                            st.write(
                                f"📑 Page number: {source['page']}"
                            )

                            with st.expander(
                                "View retrieved document content"
                            ):

                                st.write(
                                    source["content"]
                                )

                            st.divider()

                # Save assistant response

                st.session_state.chat_history.append({

                    "role": "assistant",

                    "content": answer,

                    "sources": sources

                })

            except Exception as error:

                st.error(
                    f"Unable to generate answer: {error}"
                )
