
import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.rag import process_pdf, ask_question
from app.database import (
    initialize_database,
    create_conversation,
    save_message,
    get_conversation_messages,
    get_all_conversations,
)

app = FastAPI(
    title="PDF RAG Assistant",
    description="Ask questions about uploaded PDF documents.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str


@app.on_event("startup")
def startup_event():
    initialize_database()


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "PDF RAG Assistant",
    }


@app.post("/api/upload")
async def upload_pdf(files: list[UploadFile] = File(...)):
    results = []

    for uploaded_file in files:
        filename = uploaded_file.filename or "uploaded.pdf"

        if not filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail=f"{filename} is not a PDF file."
            )

        content = await uploaded_file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail=f"{filename} is empty."
            )

        if len(content) > 20 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail=f"{filename} exceeds the 20 MB limit."
            )

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".pdf",
                delete=False
            ) as temp_file:
                temp_file.write(content)
                temp_path = temp_file.name

            result = process_pdf(temp_path, filename)
            results.append(result)

        except Exception as error:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to process {filename}: {str(error)}"
            )

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

    return {
        "message": "PDF processing completed.",
        "files": results,
    }


# Create a new conversation
@app.post("/api/conversations")
def new_conversation():
    conversation_id = create_conversation()

    return {
        "conversation_id": conversation_id,
        "message": "Conversation created successfully.",
    }


# Get all conversations
@app.get("/api/conversations")
def list_conversations():
    conversations = get_all_conversations()

    return {
        "conversations": [dict(item) for item in conversations]
    }


# Get messages from one conversation
@app.get("/api/conversations/{conversation_id}")
def get_conversation(conversation_id: int):
    conversations = get_all_conversations()

    conversation_exists = any(
        item["id"] == conversation_id
        for item in conversations
    )

    if not conversation_exists:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    messages = get_conversation_messages(conversation_id)

    return {
        "conversation_id": conversation_id,
        "messages": [dict(message) for message in messages],
    }


# Ask a question and save the conversation
@app.post("/api/conversations/{conversation_id}/messages")
def send_message(
    conversation_id: int,
    request: QuestionRequest
):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    conversations = get_all_conversations()

    conversation_exists = any(
        item["id"] == conversation_id
        for item in conversations
    )

    if not conversation_exists:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    try:
        # Retrieve earlier messages from SQLite
        history = get_conversation_messages(conversation_id)

        # Save the current user question
        save_message(
            conversation_id,
            "user",
            question
        )

        # Generate answer using earlier conversation history
        result = ask_question(
            question,
            [dict(message) for message in history]
        )

        # Save AI answer
        save_message(
            conversation_id,
            "assistant",
            result["answer"]
        )

        return {
            "conversation_id": conversation_id,
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"],
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate answer: {str(error)}"
        )
