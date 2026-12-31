
import os
from pathlib import Path

from dotenv import load_dotenv
from pypdf import PdfReader

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
    ChatGoogleGenerativeAI,
)
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate


# --------------------------------------------------
# Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
INDEX_DIR = DATA_DIR / "faiss_index"

DATA_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# Embedding models
# --------------------------------------------------

def get_embeddings(task_type):
    return GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=API_KEY,
        task_type=task_type,
        transport="rest",
    )


# --------------------------------------------------
# PDF text extraction
# --------------------------------------------------

def extract_pdf_documents(file_path, filename):
    reader = PdfReader(file_path)

    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text and text.strip():
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": filename,
                        "page": page_number,
                    },
                )
            )

    return documents


# --------------------------------------------------
# Text chunking
# --------------------------------------------------

def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120,
    )

    return splitter.split_documents(documents)


# --------------------------------------------------
# Store documents in FAISS
# --------------------------------------------------

def add_documents_to_vector_store(documents):

    embeddings = get_embeddings("RETRIEVAL_DOCUMENT")

    if INDEX_DIR.exists():

        vector_store = FAISS.load_local(
            str(INDEX_DIR),
            embeddings,
            allow_dangerous_deserialization=True,
        )

        vector_store.add_documents(documents)

    else:

        vector_store = FAISS.from_documents(
            documents,
            embeddings,
        )

    vector_store.save_local(str(INDEX_DIR))

    return len(documents)


# --------------------------------------------------
# Upload and process PDF
# --------------------------------------------------

def process_pdf(file_path, filename):

    documents = extract_pdf_documents(
        file_path,
        filename,
    )

    if not documents:
        raise ValueError(
            "No readable text found in this PDF."
        )

    chunks = split_documents(documents)

    add_documents_to_vector_store(chunks)

    return {
        "filename": filename,
        "pages": len(documents),
        "chunks": len(chunks),
    }


# --------------------------------------------------
# Retrieve relevant PDF content
# --------------------------------------------------

def retrieve_context(question, k=4):

    if not INDEX_DIR.exists():
        raise ValueError(
            "No PDF has been uploaded yet."
        )

    embeddings = get_embeddings("RETRIEVAL_QUERY")

    vector_store = FAISS.load_local(
        str(INDEX_DIR),
        embeddings,
        allow_dangerous_deserialization=True,
    )

    results = vector_store.similarity_search(
        question,
        k=k,
    )

    return results


# --------------------------------------------------
# Generate answer using Gemini
# --------------------------------------------------


# --------------------------------------------------
# Generate answer using Gemini with conversation history
# --------------------------------------------------

def ask_question(question, history=None):

    if history is None:
        history = []

    # Retrieve relevant PDF information
    retrieved_documents = retrieve_context(question)

    context = ""

    for document in retrieved_documents:

        source = document.metadata.get(
            "source", "Unknown"
        )

        page = document.metadata.get(
            "page", "Unknown"
        )

        context += (
            f"\nSource: {source}, Page: {page}\n"
            f"{document.page_content}\n"
        )

    # Format previous conversation messages
    conversation_history = ""

    for message in history:

        role = message.get("role", "user")
        content = message.get("content", "")

        if role == "user":
            conversation_history += (
                f"\nUser: {content}"
            )

        elif role == "assistant":
            conversation_history += (
                f"\nAssistant: {content}"
            )

    # Create prompt
    prompt = ChatPromptTemplate.from_template(
        """
        You are a PDF question-answering assistant.

        Your task is to answer questions using the
        information available in the uploaded PDFs.

        Instructions:

        1. Use the PDF context to answer questions.
        2. Use the conversation history to understand
           references to previous messages.
        3. If the user says "she", "he", "it", "they",
           or similar words, use the conversation history
           to understand what they refer to.
        4. If the current question depends on previous
           conversation, understand its meaning before
           answering.
        5. Do not invent facts.
        6. If the answer is not available in the PDF
           context, clearly say that the documents do
           not contain enough information.

        Previous Conversation:
        {history}

        PDF Context:
        {context}

        Current User Question:
        {question}

        Provide a clear and easy-to-understand answer.
        """
    )

    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=API_KEY,
        temperature=0.2,
    )

    chain = prompt | model

    response = chain.invoke(
        {
            "history": conversation_history,
            "context": context,
            "question": question,
        }
    )

    # Prepare source information
    sources = []

    for document in retrieved_documents:

        sources.append({
            "filename": document.metadata.get(
                "source", "Unknown"
            ),
            "page": document.metadata.get(
                "page", "Unknown"
            ),
            "content": document.page_content,
        })

    return {
        "answer": response.content,
        "sources": sources,
    }
