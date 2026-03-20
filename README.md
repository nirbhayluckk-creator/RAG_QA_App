# 📚 RAG-Based Document Q&A System

> A Retrieval-Augmented Generation (RAG) pipeline that lets you chat with your documents using natural language — powered by LangChain, OpenAI, and FAISS.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square&logo=python)
![LangChain](https://img.shields.io/badge/LangChain-0.2%2B-green?style=flat-square)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--3.5-orange?style=flat-square&logo=openai)
![FAISS](https://img.shields.io/badge/Vector%20Store-FAISS-purple?style=flat-square)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red?style=flat-square&logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)

---

## 🎯 What This Project Does

Ever wished you could just *ask questions* to a 200-page PDF instead of reading through it?

This project builds exactly that — upload any document (PDF, DOCX, or TXT), ask questions in plain English, and get accurate answers with **source citations** showing exactly which page the answer came from.

---

## 🖥️ Demo

![RAG Q&A Demo](https://your-demo-gif-link-here.gif)

> 🔗 **Live App**: [Try it on Streamlit Cloud](https://my-rag-qna.streamlit.app/) 

---

## ✨ Features

- 📄 **Multi-format support** — Upload PDF, DOCX, and TXT files
- 💬 **Conversational Q&A** — Ask follow-up questions with full chat memory
- 📎 **Source traceability** — Every answer shows the exact source file and page number
- 🧠 **Semantic search** — Finds relevant context even if you don't use exact keywords
- 🗂️ **Chat history sidebar** — Browse all previous questions in one place
- 🎨 **Clean ChatGPT-style UI** — Built with Streamlit, chat bubbles, collapsible sources
- ⚡ **Fast retrieval** — FAISS vector store for millisecond similarity search

---

## 🏗️ Architecture

```
User Question
      │
      ▼
 Embed Question          ← OpenAI text-embedding-3-small
      │
      ▼
 FAISS Vector Search     ← Top-4 most relevant chunks retrieved
      │
      ▼
 Build Prompt            ← "Answer using these chunks: ..."
      │
      ▼
 GPT-3.5-Turbo           ← Generates the final answer
      │
      ▼
 Answer + Sources        ← Displayed with page-level citations
```

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| LLM | OpenAI GPT-3.5-Turbo |
| Embeddings | OpenAI text-embedding-3-small |
| Vector Store | FAISS (Facebook AI Similarity Search) |
| RAG Framework | LangChain |
| PDF Parsing | PyMuPDF (fitz) |
| DOCX Parsing | python-docx |
| UI | Streamlit |
| Memory | LangChain ConversationBufferMemory |

---

## 📁 Project Structure

```
rag-doc-qa/
├── app.py                  # Streamlit UI — chat interface, sidebar, file upload
├── rag_pipeline.py         # Core RAG logic — embeddings, FAISS, QA chain
├── document_loader.py      # Multi-format document loader (PDF, DOCX, TXT)
├── requirements.txt        # Python dependencies
├── .env                    # API keys (not committed)
└── .gitignore
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- An [OpenAI API key](https://platform.openai.com/api-keys)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/nirbhayluckkey05/rag-doc-qa.git
cd rag-doc-qa

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up your API key
cp .env.example .env
# Edit .env and add your OpenAI key
```

### Environment Setup

Create a `.env` file in the root directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

### Run the App

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501` 🎉

---

## 📖 How to Use

1. **Upload documents** — Use the sidebar to upload one or more PDF, DOCX, or TXT files
2. **Process** — Click "🚀 Process Documents" to chunk, embed, and index your files
3. **Ask anything** — Type your question in the chat input at the bottom
4. **View sources** — Click "📎 View sources" under any answer to see which pages it came from
5. **Follow up** — Ask follow-up questions naturally — the system remembers context!

---

## 🧠 Key Concepts Implemented

### Chunking Strategy
Documents are split into 500-character chunks with 50-character overlap using `RecursiveCharacterTextSplitter`. The overlap prevents losing context at chunk boundaries.

### Retrieval
Questions are embedded and compared against all document chunks using cosine similarity via FAISS. The top 4 most relevant chunks are fetched per query.

### Conversational Memory
Uses `ConversationalRetrievalChain` which passes the full chat history to the LLM, enabling accurate follow-up questions like *"Who wrote it?"* after *"What is this document about?"*

### Source Traceability
Every chunk stores metadata (`source`, `page`) at load time. After retrieval, this metadata surfaces as collapsible source cards in the UI.

---

## ⚙️ Configuration

You can tune these parameters in `rag_pipeline.py`:

| Parameter | Default | Description |
|---|---|---|
| `chunk_size` | 500 | Characters per chunk |
| `chunk_overlap` | 50 | Overlap between chunks |
| `k` (retriever) | 4 | Number of chunks retrieved per query |
| `model` | gpt-3.5-turbo | OpenAI model used for answers |
| `temperature` | 0 | 0 = deterministic, 1 = creative |

---

## ☁️ Deployment

### Streamlit Cloud
1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) → New App → select your repo
3. In Advanced Settings → Secrets, add: `OPENAI_API_KEY = "your-key"`
4. Click Deploy ✅

---

## 💰 API Cost Estimate

| Operation | Model | Approx. Cost |
|---|---|---|
| Embedding (per 1000 chunks) | text-embedding-3-small | ~$0.002 |
| Q&A (per question) | gpt-3.5-turbo | ~$0.001–$0.003 |

> For a typical 100-page PDF (~300 chunks), embedding costs less than **$0.001**. Q&A is essentially free for personal use.

---

## 🔮 Future Improvements

- [ ] Save & reload FAISS index to disk (avoid re-processing)
- [ ] Support for web URLs as document sources
- [ ] Multi-user session isolation
- [ ] Switch to GPT-4 for more complex documents
- [ ] Add reranking (Cohere Rerank) for better retrieval accuracy
- [ ] Docker containerization for easier deployment

---

## 🤝 Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request.

1. Fork the repo
2. Create your branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push and open a PR

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Your Name**
- GitHub: [@nirbhayluckkey05](https://github.com/nirbhayluckkey05)
- LinkedIn: [nirbhayluckkey](https://linkedin.com/in/nirbhayluckkey/)

---

<p align="center">If you found this useful, please ⭐ star the repo — it helps others find it!</p>
