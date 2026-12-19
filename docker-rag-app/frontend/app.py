import os
import requests
import streamlit as st

API_URL = os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")

st.set_page_config(page_title="DocuMind | PDF AI", page_icon="📚", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #f5f7fb; }
.block-container { padding-top: 1.8rem; max-width: 1180px; }
.hero { background: linear-gradient(120deg,#172554,#1d4ed8 65%,#38bdf8); padding: 27px 30px; border-radius: 18px; color: white; margin-bottom: 22px; box-shadow: 0 12px 30px rgba(30,64,175,.15); }
.hero h1 { font-family: Manrope,sans-serif; font-size: 29px; margin: 0 0 7px 0; color: white; }
.hero p { margin: 0; color: #dbeafe; font-size: 14px; }
.metric { background:white; padding:16px 18px; border:1px solid #e5eaf3; border-radius:14px; }
.metric-label { color:#64748b; font-size:12px; font-weight:600; text-transform:uppercase; letter-spacing:.06em; }
.metric-value { color:#0f172a; font-family:Manrope,sans-serif; font-size:24px; font-weight:800; margin-top:4px; }
.panel { background:white; padding:20px; border:1px solid #e5eaf3; border-radius:16px; }
.source { background:#eff6ff; border:1px solid #dbeafe; border-radius:10px; padding:10px 12px; margin:7px 0; color:#1e3a8a; font-size:13px; }
.stButton>button { border-radius:10px; font-weight:600; }
[data-testid="stChatMessage"] { background:white; border:1px solid #e8edf5; border-radius:14px; padding:12px; }
</style>
<div class="hero"><h1>📚 DocuMind AI</h1><p>Your intelligent PDF research assistant · Upload documents, ask questions, get answers with page-level sources.</p></div>
""", unsafe_allow_html=True)

if "messages" not in st.session_state: st.session_state.messages = []
if "uploaded_names" not in st.session_state: st.session_state.uploaded_names = []

# API status and index statistics
try:
    health = requests.get(f"{API_URL}/health", timeout=5)
    health.raise_for_status()
    stats = requests.get(f"{API_URL}/stats", timeout=10).json()
    api_online = True
except requests.RequestException:
    api_online, stats = False, {"vectors": 0, "indexed": False}

c1, c2, c3 = st.columns(3)
with c1: st.markdown(f'<div class="metric"><div class="metric-label">Backend status</div><div class="metric-value">{"🟢 Online" if api_online else "🔴 Offline"}</div></div>', unsafe_allow_html=True)
with c2: st.markdown(f'<div class="metric"><div class="metric-label">Indexed chunks</div><div class="metric-value">{stats.get("vectors", 0):,}</div></div>', unsafe_allow_html=True)
with c3: st.markdown(f'<div class="metric"><div class="metric-label">Files uploaded this session</div><div class="metric-value">{len(st.session_state.uploaded_names)}</div></div>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 📂 Knowledge base")
    st.caption("Add PDF documents to your local FAISS knowledge base.")
    files = st.file_uploader("Choose PDF files", type=["pdf"], accept_multiple_files=True, help="Maximum 50 MB per PDF.")
    if st.button("⬆️ Upload and index PDFs", type="primary", use_container_width=True, disabled=not files or not api_online):
        progress = st.progress(0, text="Preparing documents...")
        for i, uploaded in enumerate(files):
            try:
                response = requests.post(f"{API_URL}/upload", files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")}, timeout=600)
                if response.ok:
                    result = response.json()
                    if uploaded.name not in st.session_state.uploaded_names: st.session_state.uploaded_names.append(uploaded.name)
                    st.success(f"{uploaded.name}: {result['chunks']} chunks indexed")
                else:
                    st.error(f"{uploaded.name}: {response.json().get('detail', response.text)}")
            except requests.RequestException as exc:
                st.error(f"Upload failed for {uploaded.name}: {exc}")
            progress.progress((i + 1) / len(files), text=f"Processed {i + 1} of {len(files)}")
        st.rerun()
    st.divider()
    st.markdown("### ⚙️ How it works")
    st.markdown("1. Upload a PDF\n2. Extract and chunk text\n3. Create Hugging Face embeddings\n4. Save vectors in FAISS\n5. Ask questions with OpenAI")
    st.caption("Your FAISS index is stored locally in the Docker data volume.")

left, right = st.columns([1.7, 1], gap="large")
with left:
    st.markdown("### 💬 Chat with your documents")
    st.caption("Ask questions in natural language. Answers are grounded in the uploaded PDFs.")
    if not api_online:
        st.warning("Backend is unavailable. Start the Docker services and refresh this page.")
    if not stats.get("indexed"):
        st.info("Your knowledge base is empty. Upload a PDF using the left sidebar to get started.")
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]): st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("📎 View source references"):
                for source in msg["sources"]:
                    st.markdown(f"<div class='source'><b>{source['filename']}</b><br>Page {source['page']}</div>", unsafe_allow_html=True)
    question = st.chat_input("Ask something about your uploaded PDFs...", disabled=not api_online or not stats.get("indexed"))
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"): st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Searching your PDFs and generating an answer..."):
                try:
                    response = requests.post(f"{API_URL}/chat", json={"question": question}, timeout=180)
                    response.raise_for_status()
                    result = response.json() 
                    st.markdown(result["answer"])
                    if result.get("sources"):
                        with st.expander("📎 View source references", expanded=True):
                            for source in result["sources"]:
                                st.markdown(f"<div class='source'><b>{source['filename']}</b><br>Page {source['page']}</div>", unsafe_allow_html=True)
                    st.session_state.messages.append({"role": "assistant", "content": result["answer"], "sources": result.get("sources", [])})
                except requests.RequestException as exc:
                    detail = "Unable to get an answer. Check the backend logs and OpenAI API key."
                    try: detail = response.json().get("detail", detail)
                    except Exception: pass
                    st.error(f"{detail} ({exc})")

with right:
    st.markdown("### ✨ About this workspace")
    st.markdown('<div class="panel"><b>Private local knowledge base</b><p style="color:#64748b;font-size:13px">PDF text and embeddings are indexed in your local FAISS volume. Only retrieved text is sent to OpenAI to generate an answer.</p><hr><b>Supported workflow</b><p style="color:#64748b;font-size:13px">Multiple PDFs · Semantic search · Context-aware answers · Page-level references · Persistent index</p></div>', unsafe_allow_html=True)
    st.markdown(" ")
    if st.button("🧹 Clear chat history", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.caption("Clearing chat does not delete your indexed PDFs.")
