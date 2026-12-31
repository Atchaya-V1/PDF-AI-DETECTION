import os

from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS


def main():
    # Load the Gemini API key from the .env file.
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY was not found. Check that it is set in your .env file."
        )

    # 1. Read text from the PDF.
    pdf_path = "sample.pdf"
    reader = PdfReader(pdf_path)

    full_text = ""
    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text()
        if page_text:
            full_text += page_text + "\n"

    if not full_text.strip():
        raise ValueError(
            "No text was extracted from sample.pdf. "
            "The PDF may contain scanned images and require OCR."
        )

    # 2. Split the extracted text into smaller chunks.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
    )
    chunks = splitter.split_text(full_text)

    print("Total chunks:", len(chunks))

    # 3. Convert each chunk into an embedding and store it in FAISS.
    embedding_model = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=api_key,
        task_type="RETRIEVAL_DOCUMENT",
    )

    vector_store = FAISS.from_texts(
        texts=chunks,
        embedding=embedding_model,
    )

    # 4. Save the FAISS index and its associated documents locally.
    vector_store.save_local("faiss_index")

    print("FAISS vector store created successfully!")
    print("Saved to: faiss_index/")


if __name__ == "__main__":
    main()
