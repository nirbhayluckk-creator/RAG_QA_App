from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_classic.chains import RetrievalQA
from langchain_core.documents import Document
from dotenv import load_dotenv
from langchain_classic.chains import ConversationalRetrievalChain
from langchain_classic.memory import ConversationBufferMemory

load_dotenv()

def build_vectorstore(documents: list[Document]) -> FAISS:
    """
    Step 1: Split documents into chunks
    Step 2: Embed each chunk using OpenAI
    Step 3: Store in FAISS vector store
    """

    # --- Chunking ---
    # Why chunk? LLMs have token limits, so we split docs into smaller pieces
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,       # Each chunk = ~500 characters
        chunk_overlap=50      # Overlap prevents losing context at boundaries
    )
    chunks = splitter.split_documents(documents)
    print(f"Total chunks created: {len(chunks)}")

    # --- Embedding + FAISS Storage ---
    # OpenAI converts each chunk into a vector (list of numbers)
    # FAISS indexes them for fast similarity search
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectorstore = FAISS.from_documents(chunks, embeddings)

    return vectorstore


def build_qa_chain(vectorstore: FAISS) -> RetrievalQA:
    """
    Builds a RetrievalQA chain:
    - Retriever: fetches top-k relevant chunks from FAISS
    - LLM: OpenAI GPT answers using those chunks as context
    """
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4}   # Fetch top 4 most relevant chunks
    )

    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    # temperature=0 → deterministic, factual answers (good for Q&A)

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",   # "stuff" = stuff all chunks into one prompt
        retriever=retriever,
        return_source_documents=True   # Shows which doc the answer came from
    )

    return qa_chain

def ask_question(qa_chain: RetrievalQA, question: str) -> dict:
    """
    Runs the question through the RAG pipeline.
    Returns the answer + source documents.
    """
    result = qa_chain.invoke({"query": question})
    return {
        "answer": result["result"],
        "sources": [doc.metadata for doc in result["source_documents"]]
    }

def build_qa_chain_conversational(vectorstore: FAISS) -> ConversationalRetrievalChain:
    """
    Conversational chain — remembers previous questions.
    Unlike RetrievalQA, this uses chat history to understand follow-up questions.
    e.g. "Who wrote it?" after "What is this document about?" works correctly.
    """
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4}
    )

    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever,
        return_source_documents=True,
        verbose=False
    )
    return chain


def ask_question_conversational(chain, question: str, chat_history: list) -> dict:
    """
    chat_history format: [(question1, answer1), (question2, answer2), ...]
    LangChain uses this to understand context of follow-up questions.
    """
    result = chain.invoke({
        "question": question,
        "chat_history": chat_history
    })
    return {
        "answer": result["answer"],
        "sources": [doc.metadata for doc in result["source_documents"]]
    }