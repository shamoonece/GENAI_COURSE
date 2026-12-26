import re
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

MD_FILE = BASE_DIR / "data" / "tn_agri_schemes.md"
VECTOR_DIR = BASE_DIR / "vector_store"

SOURCE_URL = (
    "https://agritech.tnau.ac.in/"
    "expert_system/paddy/Schemes.html"
)

EMBEDDING_MODEL = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

VECTOR_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. Load Markdown document
# --------------------------------------------------

print("Loading Markdown document...")

if not MD_FILE.exists():
    raise FileNotFoundError(
        f"Markdown file not found: {MD_FILE}"
    )

content = MD_FILE.read_text(encoding="utf-8")

if not content.strip():
    raise ValueError("Markdown document is empty.")

print(f"File loaded: {MD_FILE.name}")
print(f"Total characters: {len(content):,}")

# --------------------------------------------------
# 3. Separate main sections
# --------------------------------------------------

pattern = (
    r"(?m)^## "
    r"(Tamil Nadu State Government Schemes"
    r"|Central Government Schemes)[ \t]*$"
)

matches = list(re.finditer(pattern, content))

if len(matches) != 2:
    raise ValueError(
        "Expected two main scheme sections."
    )

documents = []

for i, match in enumerate(matches):

    section_name = match.group(1)

    start = match.end()

    end = (
        matches[i + 1].start()
        if i + 1 < len(matches)
        else len(content)
    )

    section_content = content[start:end].strip()

    if not section_content:
        raise ValueError(
            f"Empty section: {section_name}"
        )

    source_anchor = (
        "#sls" if i == 0 else "#cs"
    )

    document = Document(
        page_content=section_content,
        metadata={
            "source": MD_FILE.name,
            "source_url": SOURCE_URL + source_anchor,
            "section": section_name,
            "historical_source": True
        }
    )

    documents.append(document)

    print(f"Section loaded: {section_name}")

# --------------------------------------------------
# 4. Split documents into chunks
# --------------------------------------------------

print("\nSplitting documents into chunks...")

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=["\n\n", "\n", " ", ""],
    add_start_index=True
)

chunks = text_splitter.split_documents(documents)

if not chunks:
    raise ValueError("No chunks generated.")

# Add unique chunk identifiers
for i, chunk in enumerate(chunks, start=1):

    chunk.metadata["chunk_id"] = f"CHUNK_{i:03d}"

    chunk.page_content = (
        f"Section: {chunk.metadata['section']}\n\n"
        + chunk.page_content
    )

print(f"Total chunks generated: {len(chunks)}")

# --------------------------------------------------
# 5. Load Hugging Face embedding model
# --------------------------------------------------

print("\nLoading Hugging Face embedding model...")

embeddings = HuggingFaceEmbeddings(
    model_name=EMBEDDING_MODEL,
    model_kwargs={
        "device": "cpu"
    },
    encode_kwargs={
        "normalize_embeddings": True
    }
)

print("Embedding model loaded successfully.")

# --------------------------------------------------
# 6. Create FAISS vector database
# --------------------------------------------------

print("\nGenerating embeddings...")
print("Creating FAISS vector database...")

vector_store = FAISS.from_documents(
    documents=chunks,
    embedding=embeddings
)

# --------------------------------------------------
# 7. Save vector database locally
# --------------------------------------------------

vector_store.save_local(str(VECTOR_DIR))

print("FAISS vector database saved successfully.")

# --------------------------------------------------
# 8. Test semantic retrieval
# --------------------------------------------------

test_question = (
    "What incentives are provided for "
    "certified paddy seed production?"
)

print("\n" + "=" * 55)
print("TESTING VECTOR RETRIEVAL")
print("=" * 55)

print(f"\nQuestion: {test_question}")

results = vector_store.similarity_search(
    test_question,
    k=3
)

for i, result in enumerate(results, start=1):

    print(f"\nResult {i}")
    print("-" * 55)

    print(
        f"Chunk ID: "
        f"{result.metadata['chunk_id']}"
    )

    print(
        f"Section: "
        f"{result.metadata['section']}"
    )

    print(
        f"Source: "
        f"{result.metadata['source']}"
    )

    print(
        f"URL: "
        f"{result.metadata['source_url']}"
    )

    print("\nRetrieved Content:")
    print(result.page_content)

# --------------------------------------------------
# 9. Display execution summary
# --------------------------------------------------

print("\n" + "=" * 55)
print("VECTOR DATABASE CREATED SUCCESSFULLY")
print("=" * 55)

print(f"Source file      : {MD_FILE.name}")
print(f"Sections         : {len(documents)}")
print(f"Total chunks     : {len(chunks)}")
print(f"Chunk size       : {CHUNK_SIZE}")
print(f"Chunk overlap    : {CHUNK_OVERLAP}")
print(f"Embedding model  : {EMBEDDING_MODEL}")
print(f"Vector dimension : {vector_store.index.d}")
print(f"Indexed vectors  : {vector_store.index.ntotal}")
print(f"Storage location : {VECTOR_DIR}")

print("=" * 55)