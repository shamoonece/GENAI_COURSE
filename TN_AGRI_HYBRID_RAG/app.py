"""Streamlit frontend for Tamil Nadu paddy schemes Hybrid RAG.

Place next to hybrid_retriever.py, .env, data/ and vector_store/.
Run: python -m streamlit run app.py
"""
import os
import re
from time import perf_counter
from urllib.parse import urlparse

import streamlit as st

from hybrid_retriever import HybridRetriever


EXAMPLE_QUESTIONS = (
    "What incentives are provided for certified paddy seed production?",
    "Who is eligible for the Seed Village Scheme?",
    "What subsidies are available for agricultural machinery?",
)

HISTORY_KEY = "tn_agri_chat_history"
RETRIEVER_KEY = "tn_agri_retriever"


def retrieval_mode(use_vector, use_graph):
    if use_vector and use_graph:
        return "Hybrid RAG"
    if use_vector:
        return "Vector RAG"
    if use_graph:
        return "Knowledge Graph RAG"
    return "Retrieval disabled"


def get_retriever():
    # Streamlit reruns the script on widget changes. Keep the lazy-loaded
    # retriever in this session so indexes and embeddings are not rebuilt.
    if RETRIEVER_KEY not in st.session_state:
        st.session_state[RETRIEVER_KEY] = HybridRetriever()
    return st.session_state[RETRIEVER_KEY]


def clear_conversation():
    st.session_state[HISTORY_KEY] = []


def reset_retrieval_cache():
    # Clears only the in-memory instance. Never deletes files or graph nodes.
    st.session_state.pop(RETRIEVER_KEY, None)


def safe_error(exc):
    message = str(exc)
    for var in ("OPENAI_API_KEY", "NEO4J_PASSWORD", "HF_TOKEN"):
        value = os.getenv(var)
        if value:
            message = message.replace(value, "[redacted]")
    # Avoid repeating API key-like strings embedded in connector exceptions.
    message = re.sub(r"\bsk-[A-Za-z0-9_-]{8,}", "[redacted]", message)
    return f"{type(exc).__name__}: {message}"


def safe_source_url(value):
    """Only turn links from the known primary source into clickable URLs."""
    if not isinstance(value, str):
        return None
    parts = urlparse(value)
    if (
        parts.scheme == "https"
        and parts.hostname == "agritech.tnau.ac.in"
        and not parts.username
        and not parts.password
        and not re.search(r"[\s<>()\[\]]", value)
    ):
        return value
    return None


def display_source_link(url):
    safe = safe_source_url(url)
    if safe:
        st.markdown(f"[Open original TNAU source]({safe})")


def source_ids_in_answer(answer):
    return set(re.findall(r"\[([VG]\d+)\]", answer or ""))


def run_question(question, settings, retriever=None):
    """Return one stored conversation turn, including sources on LLM failure.

    Dependency injection via 'retriever' allows offline testing with a mock.
    """
    question = question.strip()
    if not question:
        raise ValueError("Enter a question.")
    if not settings["use_vector"] and not settings["use_graph"]:
        raise ValueError("Enable at least one retrieval method.")

    turn = {
        "question": question,
        "mode": retrieval_mode(settings["use_vector"], settings["use_graph"]),
        "settings": dict(settings),
        "result": None,
        "answer": "",
        "error": None,
        "error_stage": None,
        "invalid_citations": [],
        "elapsed_seconds": 0.0,
    }
    start = perf_counter()

    try:
        turn["error_stage"] = "retrieval"
        client = retriever if retriever is not None else get_retriever()
        with st.spinner("Retrieving relevant source evidence..."):
            turn["result"] = client.retrieve(
                question,
                use_vector=settings["use_vector"],
                use_graph=settings["use_graph"],
                vector_k=settings["vector_k"],
                graph_k=settings["graph_k"],
                scheme_k=settings["scheme_k"],
            )

        if settings["retrieve_only"]:
            turn["answer"] = ""
        else:
            turn["error_stage"] = "answer generation"
            with st.spinner("Generating an answer from retrieved evidence..."):
                turn["answer"] = client.generate_answer(turn["result"])

            valid = {
                row["id"] for row in
                turn["result"]["vector_sources"] + turn["result"]["graph_sources"]
            }
            turn["invalid_citations"] = sorted(
                source_ids_in_answer(turn["answer"]) - valid
            )
        turn["error_stage"] = None

    except Exception as exc:
        turn["error"] = safe_error(exc)
    finally:
        turn["elapsed_seconds"] = round(perf_counter() - start, 2)

    return turn


def render_vector_sources(sources):
    if not sources:
        return
    with st.expander(f"FAISS document sources ({len(sources)})"):
        st.caption("Lower FAISS L2 distance indicates a closer embedding match.")
        for i, row in enumerate(sources):
            if i:
                st.divider()
            st.markdown(f"**[{row['id']}] {row.get('chunk_id') or 'Document chunk'}**")
            st.caption(
                f"{row.get('section') or 'Unknown section'} · "
                f"{row.get('source') or 'Markdown source'}"
            )
            if row.get("distance") is not None:
                st.caption(f"L2 distance: {float(row['distance']):.3f}")
            display_source_link(row.get("source_url"))
            # Code display keeps the exact raw Markdown available for inspection.
            st.code(row.get("content", ""), language="markdown")


def render_graph_sources(sources):
    if not sources:
        return
    with st.expander(f"Neo4j Knowledge Graph evidence ({len(sources)})"):
        st.caption("The ranking score orders graph facts; it is not a confidence percentage.")
        for i, row in enumerate(sources):
            if i:
                st.divider()
            st.markdown(f"**[{row['id']}] {row.get('scheme', 'Scheme')}**")
            st.code(row.get("relationship", ""), language=None)
            entity = row.get("entity", "")
            if entity and entity != row.get("scheme"):
                st.caption(f"Related entity: {entity}")
            if row.get("score") is not None:
                st.caption(f"Graph rank score: {float(row['score']):.3f}")
            st.markdown(row.get("detail", "") or "No extracted detail.")
            lines = row.get("evidence_line_ids") or []
            if lines:
                st.caption("Source line IDs: " + ", ".join(lines))
            segments = row.get("segment_ids") or []
            if segments:
                st.caption("Graph segment: " + ", ".join(segments))
            for url in dict.fromkeys(row.get("source_urls") or []):
                display_source_link(url)
            evidence = row.get("evidence") or []
            if evidence:
                st.caption("Original supporting text")
                st.code("\n\n".join(evidence), language="markdown")
            else:
                st.warning("No original evidence was recorded for this relationship.")


def render_turn(turn, show_vector, show_graph):
    with st.chat_message("user"):
        st.markdown(turn["question"])
    with st.chat_message("assistant"):
        st.caption(
            f"{turn['mode']} · {turn['elapsed_seconds']:.2f} s"
            + (" · Retrieval only" if turn["settings"]["retrieve_only"] else "")
        )
        if turn["error"]:
            st.error(
                f"Unable to complete {turn['error_stage'] or 'the request'}. "
                "Check your connection and project configuration, then try again."
            )
            with st.expander("Diagnostic details"):
                st.code(turn["error"], language=None)
        elif turn["settings"]["retrieve_only"]:
            st.info("Retrieval completed without an OpenAI answer-generation call. "
                    "Inspect the evidence below.")
        elif turn["answer"]:
            st.markdown(turn["answer"])
            if turn["invalid_citations"]:
                st.warning(
                    "The answer references unavailable evidence IDs: "
                    + ", ".join(turn["invalid_citations"])
                    + ". Check the original evidence before relying on the answer."
                )
            elif not source_ids_in_answer(turn["answer"]) and turn["result"] and (
                turn["result"]["vector_sources"] or turn["result"]["graph_sources"]
            ):
                st.caption("No inline source IDs were included in this response. "
                           "Review retrieved evidence before relying on it.")
        else:
            st.info("No answer was generated.")

        result = turn["result"]
        if result is not None:
            vector = result["vector_sources"]
            graph = result["graph_sources"]
            a, b, c = st.columns(3)
            a.metric("Vector chunks", len(vector))
            b.metric("Graph facts", len(graph))
            c.metric("Evidence items", len(vector) + len(graph))
            if show_vector:
                render_vector_sources(vector)
            if show_graph:
                render_graph_sources(graph)
            if (vector and not show_vector) or (graph and not show_graph):
                st.caption("Some evidence is hidden. Enable its display in the sidebar.")


def main():
    st.set_page_config(
        page_title="TN Agri Schemes",
        page_icon="🌾",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.session_state.setdefault(HISTORY_KEY, [])

    with st.sidebar:
        st.header("Retrieval settings")
        use_vector = st.toggle(
            "Vector retrieval (FAISS)", value=True,
            help="Retrieve original Markdown chunks using semantic similarity.",
            key="tn_use_vector",
        )
        use_graph = st.toggle(
            "Knowledge Graph (Neo4j)", value=True,
            help="Retrieve schemes and connected facts, subsidies and eligibility rules.",
            key="tn_use_graph",
        )

        mode = retrieval_mode(use_vector, use_graph)
        if use_vector or use_graph:
            st.success(f"Active mode: {mode}")
        else:
            st.warning("Enable at least one retrieval method.")

        st.subheader("Evidence display")
        show_vector = st.toggle("Show FAISS sources", value=True, key="tn_show_vector")
        show_graph = st.toggle("Show Neo4j evidence", value=True, key="tn_show_graph")
        st.caption("Display settings do not change retrieval or answer generation.")

        with st.expander("Advanced retrieval settings"):
            vector_k = st.slider(
                "Vector chunks", 1, 20, 5,
                disabled=not use_vector, key="tn_vector_k",
            )
            graph_k = st.slider(
                "Graph facts", 1, 30, 12,
                disabled=not use_graph, key="tn_graph_k",
            )
            scheme_k = st.slider(
                "Graph schemes to consider", 1, 10, 4,
                disabled=not use_graph, key="tn_scheme_k",
            )
            retrieve_only = st.toggle(
                "Retrieve only (no AI answer)", value=False,
                help="Inspect retrieval quality without an OpenAI API call.",
                key="tn_retrieve_only",
            )

        st.divider()
        st.button(
            "Clear conversation", on_click=clear_conversation,
            use_container_width=True,
        )
        st.button(
            "Reload retrieval cache", on_click=reset_retrieval_cache,
            use_container_width=True,
            help="Reload the trusted local FAISS index and current Neo4j evidence "
                 "on the next question. Does not modify either database.",
        )
        st.caption("Source: TNAU Agritech Portal")
        st.markdown(
            "[View scheme reference](https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html#cs)"
        )

    st.title("🌾 TN Agri Schemes")
    st.caption("Paddy scheme research · FAISS + Neo4j Hybrid RAG")
    st.warning(
        "Source information is historical. Verify current subsidy amounts, "
        "eligibility and scheme availability with the appropriate authorities before applying."
    )

    settings = {
        "use_vector": use_vector,
        "use_graph": use_graph,
        "vector_k": vector_k,
        "graph_k": graph_k,
        "scheme_k": scheme_k,
        "retrieve_only": retrieve_only,
    }

    history = st.session_state[HISTORY_KEY]
    has_retrieval = use_vector or use_graph
    sample_question = None
    if not history:
        st.subheader("Explore agricultural schemes")
        st.write("Ask about paddy seed production, financial assistance, eligibility or officials to contact.")
        for i, example in enumerate(EXAMPLE_QUESTIONS):
            if st.button(
                example, key=f"tn_example_{i}",
                disabled=not has_retrieval, use_container_width=True,
            ):
                sample_question = example
    else:
        for turn in history:
            render_turn(turn, show_vector, show_graph)

    if not has_retrieval:
        st.info("Enable FAISS or Knowledge Graph retrieval in the sidebar to ask a question.")

    st.caption(
        "Conversation history is kept during this browser session. "
        "For follow-up questions, include the scheme name; each question is retrieved independently."
    )
    typed_question = st.chat_input(
        "Ask about Tamil Nadu paddy schemes...",
        disabled=not has_retrieval,
        key="tn_question",
    )
    question = typed_question or sample_question
    if question and question.strip() and has_retrieval:
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            turn = run_question(question, settings)
        st.session_state[HISTORY_KEY].append(turn)
        # The next run renders the stored turn, not another API call.
        st.rerun()


if __name__ == "__main__":
    main()
