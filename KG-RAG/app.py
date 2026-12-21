
import streamlit as st

from chatbot import ask_question

# --------------------------------------------------
# 1. Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Tamil Nadu Government Schemes",
    page_icon="🌾",
    layout="wide"
)

# --------------------------------------------------
# 2. Custom styling
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #f5f7f9;
    color: #17202a;
}

.stChatMessage {
    background-color: white;
    border-radius: 12px;
    padding: 12px;
    border: 1px solid #e5e7eb;
    color: #17202a;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# 3. Application heading
# --------------------------------------------------

st.title("🌾 Tamil Nadu Government Schemes")

st.subheader(
    "AI-Powered Knowledge Graph RAG Assistant"
)

st.caption(
    "Powered by Neo4j, LangChain and OpenAI"
)

# --------------------------------------------------
# 4. Sidebar
# --------------------------------------------------

with st.sidebar:

    st.header("About the Application")

    st.metric("Indexed Government Schemes", 53)

    st.metric("Node Types", 10)

    st.metric("Relationship Types", 9)

    st.divider()

    st.markdown("### Technology Stack")

    st.markdown("""
    - Python
    - BeautifulSoup
    - LangChain
    - OpenAI
    - Neo4j AuraDB
    - Cypher
    - Streamlit
    """)

    st.divider()

    st.info(
        "Scheme information is based on scraped "
        "government website content. Verify current "
        "eligibility and availability before applying."
    )

    if st.button(
        "Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.rerun()

# --------------------------------------------------
# 5. Initialize chat history
# --------------------------------------------------

if "messages" not in st.session_state:

    st.session_state.messages = []

# --------------------------------------------------
# 6. Display previous messages
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("details"):

            details = message["details"]

            st.caption(
                f"Matched schemes: "
                f"{details['matched_schemes']}"
            )

            with st.expander("Search Parameters"):

                st.json(details["intent"])

            with st.expander("Retrieved Sources"):

                for source in details["sources"]:

                    url = source["url"]

                    if url and url.startswith(
                        ("https://", "http://")
                    ):

                        st.markdown(
                            f"- [{source['scheme']}]"
                            f"({url})"
                        )

# --------------------------------------------------
# 7. Accept user question
# --------------------------------------------------

question = st.chat_input(
    "Ask about Tamil Nadu government schemes..."
)

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner(
            "Searching the Knowledge Graph..."
        ):

            try:

                result = ask_question(question)

                st.markdown(result["answer"])

                st.caption(
                    f"Matched schemes: "
                    f"{result['matched_schemes']}"
                )

                with st.expander(
                    "Search Parameters"
                ):

                    st.json(result["intent"])

                with st.expander(
                    "Retrieved Sources"
                ):

                    for source in result["sources"]:

                        url = source["url"]

                        if url and url.startswith(
                            ("https://", "http://")
                        ):

                            st.markdown(
                                f"- [{source['scheme']}]"
                                f"({url})"
                            )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "details": result
                })

            except Exception as error:

                st.error(
                    f"Unable to process question: "
                    f"{error}"
                )
