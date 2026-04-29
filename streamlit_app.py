import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Weii World Encyclopedia",
    page_icon="🔥",
    layout="centered",
)

# Sidebar
with st.sidebar:
    st.title("🔥 Weii Encyclopedia")
    st.caption("RAG-powered world lore assistant")

    try:
        health = requests.get(f"{API_URL}/health", timeout=3).json()
        st.success(f"Online — {health.get('chunks_loaded', '?')} chunks loaded")
    except Exception:
        st.error("Backend offline")
        st.code("uvicorn app.main:app --reload")
        st.stop()

    st.divider()
    top_k = st.slider("Context chunks", min_value=1, max_value=8, value=3)

    st.divider()
    st.markdown("**Suggested questions**")
    suggestions = [
        "What races live in Weii?",
        "Who is the current Prime Minister?",
        "What happened during the Ember War?",
        "What is the population of Weii?",
        "What religions are practiced in Weii?",
        "What is the geography of Weii?",
    ]
    for suggestion in suggestions:
        if st.button(suggestion, use_container_width=True):
            st.session_state["prefill"] = suggestion

    st.divider()
    if st.button("Clear chat", use_container_width=True):
        st.session_state["messages"] = []

# Init chat history
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Render chat history
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🔥"):
        st.markdown(msg["content"])
        if msg.get("sources"):
            st.caption("Sources: " + " · ".join(msg["sources"]))
        if msg.get("chunks"):
            with st.expander("View retrieved context"):
                for i, chunk in enumerate(msg["chunks"], 1):
                    st.markdown(f"**Chunk {i}**")
                    st.text(chunk)
                    if i < len(msg["chunks"]):
                        st.divider()

# Handle suggested question prefill
prefill = st.session_state.pop("prefill", None)

# Chat input
question = st.chat_input("Ask anything about Weii...") or prefill

if question:
    st.session_state["messages"].append({"role": "user", "content": question})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="🔥"):
        with st.spinner("Searching the archives..."):
            try:
                response = requests.post(
                    f"{API_URL}/ask",
                    json={"question": question, "top_k": top_k},
                    timeout=30,
                )
                response.raise_for_status()
                data = response.json()

                st.markdown(data["answer"])
                st.caption("Sources: " + " · ".join(data["sources"]))

                with st.expander("View retrieved context"):
                    for i, chunk in enumerate(data["retrieved_chunks"], 1):
                        st.markdown(f"**Chunk {i}**")
                        st.text(chunk)
                        if i < len(data["retrieved_chunks"]):
                            st.divider()

                st.session_state["messages"].append({
                    "role": "assistant",
                    "content": data["answer"],
                    "sources": data["sources"],
                    "chunks": data["retrieved_chunks"],
                })

            except requests.HTTPError as e:
                err = f"API error: {e.response.text}"
                st.error(err)
                st.session_state["messages"].append({"role": "assistant", "content": err})
            except Exception as e:
                err = f"Something went wrong: {e}"
                st.error(err)
                st.session_state["messages"].append({"role": "assistant", "content": err})
