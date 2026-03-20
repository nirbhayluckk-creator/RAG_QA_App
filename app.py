import streamlit as st
from doc_loader import load_documents
from rag_pipeline import build_vectorstore, build_qa_chain_conversational, ask_question_conversational
import tempfile, os

st.set_page_config(page_title="RAG Document Q&A", page_icon="📚", layout="wide")

# --- Custom CSS for chat bubbles ---
st.markdown("""
<style>
.user-bubble {
    background-color: #DCF8C6;
    padding: 10px 15px;
    border-radius: 15px 15px 0px 15px;
    margin: 5px 0;
    max-width: 80%;
    margin-left: auto;
    color: black;
}
.bot-bubble {
    background-color: #F1F0F0;
    padding: 10px 15px;
    border-radius: 15px 15px 15px 0px;
    margin: 5px 0;
    max-width: 80%;
    color: black;
}
.source-tag {
    font-size: 11px;
    color: gray;
    margin-top: 4px;
}
</style>
""", unsafe_allow_html=True)

# --- Session State Initialization ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []        # Stores (question, answer, sources)
if "qa_chain" not in st.session_state:
    st.session_state.qa_chain = None
if "langchain_history" not in st.session_state:
    st.session_state.langchain_history = []   # LangChain's internal memory format

st.markdown("""
<style>
/* ...your existing styles... */

.source-card {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 12px;
    background-color: #f9f9f9;
    border-left: 3px solid #4CAF50;
    border-radius: 6px;
    margin-bottom: 8px;
}
.source-icon { font-size: 20px; }
.source-filename {
    font-size: 13px;
    font-weight: 600;
    color: #333;
}
.source-page {
    font-size: 11px;
    color: gray;
}
</style>
""", unsafe_allow_html=True)

# --- Layout: Sidebar + Main ---
with st.sidebar:
    st.title("📚 RAG Q&A System")
    st.markdown("---")

    # File Upload
    uploaded_files = st.file_uploader(
        "Upload PDF, DOCX, or TXT files",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files and st.button("🚀 Process Documents"):
        temp_paths = []
        with tempfile.TemporaryDirectory() as tmpdir:
            for file in uploaded_files:
                path = os.path.join(tmpdir, file.name)
                with open(path, "wb") as f:
                    f.write(file.read())
                temp_paths.append(path)

            with st.spinner("Processing..."):
                documents = load_documents(temp_paths)
                vectorstore = build_vectorstore(documents)
                st.session_state.qa_chain = build_qa_chain_conversational(vectorstore)

        st.success(f"✅ {len(uploaded_files)} file(s) ready!")

    st.markdown("---")

    # Chat History in Sidebar
    st.markdown("### 🕘 Chat History")
    if st.session_state.chat_history:
        for i, (q, _, _) in enumerate(st.session_state.chat_history):
            st.markdown(f"`Q{i+1}:` {q[:50]}{'...' if len(q) > 50 else ''}")
    else:
        st.markdown("_No history yet_")

    # Clear chat button
    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_history = []
        st.session_state.langchain_history = []
        st.rerun()

# --- Main Chat Area ---
st.title("💬 Ask Your Documents")

if st.session_state.qa_chain is None:
    st.info("👈 Upload and process your documents from the sidebar to get started!")
else:
    # Display chat bubbles
    for (question, answer, sources) in st.session_state.chat_history:
        # User bubble
        st.markdown(f'<div class="user-bubble">🧑 {question}</div>', unsafe_allow_html=True)
        # Bot bubble
        st.markdown(f'<div class="bot-bubble">🤖 {answer}</div>', unsafe_allow_html=True)

        with st.expander(f"📎 View {len(sources)} source(s)"):
            for i, src in enumerate(sources):
                file_name = os.path.basename(src.get('source', 'Unknown'))
                page = src.get('page', 'N/A')
                st.markdown(f"""
                <div class="source-card">
                    <span class="source-icon">📄</span>
                    <div>
                        <div class="source-filename">{file_name}</div>
                        <div class="source-page">Page {page}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # Question input at the bottom
    st.markdown("---")
    question = st.chat_input("Ask something from your documents...")

    if question:
        with st.spinner("Thinking..."):
            response = ask_question_conversational(
                st.session_state.qa_chain,
                question,
                st.session_state.langchain_history
            )

        # Update histories
        st.session_state.chat_history.append((
            question,
            response["answer"],
            response["sources"]
        ))
        st.session_state.langchain_history.append((question, response["answer"]))

        st.rerun()