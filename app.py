import streamlit as st

from rag import (
    load_repository,
    answer_question
)

st.set_page_config(
    page_title="GitHub Repository Assistant",
    layout="wide"
)

st.title("GitHub Repository Assistant")

if "repo_loaded" not in st.session_state:
    st.session_state.repo_loaded = False


if not st.session_state.repo_loaded:

    st.subheader("Repository Setup")

    repo_url = st.text_input(
        "GitHub Repository URL",
        placeholder="https://github.com/user/repository"
    )

    groq_key = st.text_input(
        "Groq API Key",
        type="password"
    )

    st.markdown("---")

    chunk_size = st.slider(
        "Chunk Size",
        min_value=200,
        max_value=2000,
        value=800,
        step=50
    )

    overlap = st.slider(
        "Chunk Overlap",
        min_value=0,
        max_value=800,
        value=150,
        step=10
    )

    top_k_faiss = st.slider(
        "FAISS Results",
        min_value=1,
        max_value=50,
        value=20
    )

    top_k_bm25 = st.slider(
        "BM25 Results",
        min_value=1,
        max_value=50,
        value=20
    )

    max_chunks = st.slider(
        "Context Chunks",
        min_value=1,
        max_value=20,
        value=10
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.1
    )

    if st.button(
        "Index Repository",
        type="primary",
        use_container_width=True
    ):

        if not repo_url.strip():

            st.error(
                "Please enter a GitHub repository URL."
            )

        elif not groq_key.strip():

            st.error(
                "Please enter a Groq API Key."
            )

        else:

            progress = st.progress(0)

            status = st.empty()

            status.info(
                "Cloning repository..."
            )

            progress.progress(10)

            try:

                stats = load_repository(
                    repo_url=repo_url,
                    groq_api_key=groq_key,
                    chunk_size=chunk_size,
                    overlap=overlap
                )

                progress.progress(100)

                status.success(
                    "Repository Indexed Successfully!"
                )

                st.session_state.repo_loaded = True

                st.session_state.repo_url = repo_url

                st.session_state.temperature = temperature

                st.session_state.top_k_faiss = top_k_faiss

                st.session_state.top_k_bm25 = top_k_bm25

                st.session_state.max_chunks = max_chunks

                st.session_state.stats = stats

                st.rerun()

            except Exception as e:

                st.error(
                    f"Error: {str(e)}"
                )



# CHAT SCREEN
else:

    st.success(
        "Repository Indexed Successfully"
    )

    st.write(
        f"**Repository:** {st.session_state.repo_url}"
    )

    st.write(
        f"**Files Indexed:** {st.session_state.stats['files']}"
    )

    st.write(
        f"**Chunks Indexed:** {st.session_state.stats['chunks']}"
    )

    col1, col2 = st.columns([3, 1])

    with col2:

        if st.button(
            "🔄 Analyze Another Repository"
        ):

            st.session_state.clear()

            st.rerun()

    st.markdown("---")

    question = st.chat_input(
        "Ask a question about the repository..."
    )

    if question:

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching repository..."
            ):

                answer = answer_question(
                    question=question,
                    temperature=st.session_state.temperature,
                    top_k_faiss=st.session_state.top_k_faiss,
                    top_k_bm25=st.session_state.top_k_bm25,
                    max_chunks=st.session_state.max_chunks
                )

                st.write(answer)