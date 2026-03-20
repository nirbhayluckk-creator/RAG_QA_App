import os
from langchain_core.documents import Document
import fitz  # PyMuPDF for PDFs
from docx import Document as DocxDocument

def load_documents(file_paths: list[str]) -> list[Document]:
    """
    Accepts a list of file paths (PDF, DOCX, TXT).
    Returns a list of LangChain Document objects.
    """
    documents = []

    for path in file_paths:
        ext = os.path.splitext(path)[-1].lower()

        if ext == ".pdf":
            docs = load_pdf(path)
        elif ext == ".docx":
            docs = load_docx(path)
        elif ext == ".txt":
            docs = load_txt(path)
        else:
            print(f"Unsupported file type: {ext}, skipping.")
            continue

        documents.extend(docs)

    return documents


def load_pdf(path: str) -> list[Document]:
    pdf = fitz.open(path)
    docs = []
    for i, page in enumerate(pdf):
        text = page.get_text()
        if text.strip():
            docs.append(Document(page_content=text, metadata={"source": path, "page": i + 1}))
    return docs


def load_docx(path: str) -> list[Document]:
    doc = DocxDocument(path)
    full_text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
    return [Document(page_content=full_text, metadata={"source": path})]


def load_txt(path: str) -> list[Document]:
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    return [Document(page_content=text, metadata={"source": path})]