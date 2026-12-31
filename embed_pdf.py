
import os
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Step 1: Load API key
load_dotenv()

# Step 2: Read PDF
reader = PdfReader("sample.pdf")

full_text = ""

for page in reader.pages:
    text = page.extract_text()
    if text:
        full_text += text + "\n"

# Step 3: Split PDF text into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = splitter.split_text(full_text)

print("Total chunks:", len(chunks))

# Step 4: Initialize embedding model
embedding_model = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=os.getenv("GEMINI_API_KEY"),
    task_type="RETRIEVAL_DOCUMENT"
)

# Step 5: Convert chunks into embeddings
vectors = embedding_model.embed_documents(chunks)

# Step 6: Display results
print("Total vectors:", len(vectors))
print("Dimensions per vector:", len(vectors[0]))

print("\nFirst chunk:")
print(chunks[0])

print("\nFirst vector (first 10 numbers):")
print(vectors[0][:10])