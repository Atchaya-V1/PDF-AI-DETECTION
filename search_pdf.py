
import os

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS


def main():
    # 1. Load environment variables
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found!")

    # 2. Initialize embedding model for user questions
    embedding_model = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=api_key,
        task_type="RETRIEVAL_QUERY"
    )

    # 3. Load the saved FAISS index
    vector_store = FAISS.load_local(
        "faiss_index",
        embedding_model,
        allow_dangerous_deserialization=True
    )

    # 4. Ask a question
    question = "What is Retrieval Augmented Generation?"

    # 5. Search for the 3 most relevant chunks
    results = vector_store.similarity_search(
        question,
        k=3
    )

    # 6. Display retrieved content
    print("\nUser Question:", question)
    print("\nRetrieved PDF Content:")

    for index, document in enumerate(results, start=1):
        print(f"\n--- Result {index} ---")
        print(document.page_content)


if __name__ == "__main__":
    main()
