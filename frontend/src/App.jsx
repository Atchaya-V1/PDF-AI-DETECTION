
import { useState, useEffect } from "react";

import FileUpload from "./components/FileUpload";
import ChatWindow from "./components/ChatWindow";

import {
  uploadPDFs,
  createConversation,
  getConversations,
  getConversation,
  sendConversationMessage,
  checkBackend,
} from "./services/api";

import {
  Bot,
  FileText,
  Activity,
  Plus,
  MessageSquare,
} from "lucide-react";

import "./App.css";

function App() {
  const [messages, setMessages] = useState([]);
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [conversations, setConversations] = useState([]);

  const [activeConversationId, setActiveConversationId] = useState(null);

  const [uploading, setUploading] = useState(false);
  const [asking, setAsking] = useState(false);
  const [loadingConversation, setLoadingConversation] = useState(false);

  const [error, setError] = useState("");
  const [backendOnline, setBackendOnline] = useState(false);

  // Load saved conversations and check backend
  useEffect(() => {
    async function initializeApp() {
      try {
        await checkBackend();
        setBackendOnline(true);

        const result = await getConversations();

        const savedConversations = Array.isArray(result)
          ? result
          : result.conversations || [];

        setConversations(savedConversations);
      } catch (err) {
        setBackendOnline(false);
        setError(err.message || "Could not connect to backend.");
      }
    }

    initializeApp();
  }, []);

  // Create a new conversation
  async function handleNewConversation() {
    setError("");
    setMessages([]);
    setActiveConversationId(null);

    try {
      const result = await createConversation();
      const newId = result.conversation_id;

      setActiveConversationId(newId);

      const updatedConversations = await getConversations();

      setConversations(
        Array.isArray(updatedConversations)
          ? updatedConversations
          : updatedConversations.conversations || []
      );
    } catch (err) {
      setError(err.message || "Could not create conversation.");
    }
  }

  // Open an existing conversation
  async function handleOpenConversation(conversation) {
    const conversationId = conversation.id ?? conversation.conversation_id;

    if (conversationId === undefined) {
      setError("Invalid conversation ID.");
      return;
    }

    setLoadingConversation(true);
    setError("");
    setActiveConversationId(conversationId);

    try {
      const result = await getConversation(conversationId);

      const savedMessages = result.messages || [];

      setMessages(
        savedMessages.map((message) => ({
          role: message.role,
          content: message.content,
          sources: message.sources || [],
        }))
      );
    } catch (err) {
      setError(err.message || "Could not load conversation.");
    } finally {
      setLoadingConversation(false);
    }
  }

  // Upload PDF files
  async function handleUpload(files) {
    setUploading(true);
    setError("");

    try {
      const result = await uploadPDFs(files);

      setUploadedFiles((previous) => [
        ...previous,
        ...result.files,
      ]);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: `Successfully processed ${result.files.length} PDF document(s). You can now ask questions about them.`,
          includeInHistory: false,
        },
      ]);
    } catch (err) {
      setError(err.message || "PDF upload failed.");
    } finally {
      setUploading(false);
    }
  }

  // Send a question and save it in the active conversation
  async function handleSendQuestion(question) {
    setError("");
    setAsking(true);

    try {
      let conversationId = activeConversationId;

      // Create a conversation automatically if none is selected
      if (!conversationId) {
        const result = await createConversation();

        conversationId = result.conversation_id;
        setActiveConversationId(conversationId);
      }

      // Display the user's question
      setMessages((previous) => [
        ...previous,
        {
          role: "user",
          content: question,
        },
      ]);

      // Backend loads previous messages from SQLite
      const result = await sendConversationMessage(
        conversationId,
        question
      );

      // Display Gemini's answer
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: result.answer,
          sources: result.sources || [],
        },
      ]);

      // Refresh conversation list
      const updatedConversations = await getConversations();

      setConversations(
        Array.isArray(updatedConversations)
          ? updatedConversations
          : updatedConversations.conversations || []
      );
    } catch (err) {
      setError(err.message || "Could not generate an answer.");
    } finally {
      setAsking(false);
    }
  }

  return (
    <div className="app-container">

      {/* Header */}
      <header className="app-header">
        <div className="brand">
          <div className="brand-icon">
            <Bot size={25} />
          </div>

          <div>
            <h1>PDF Assistant</h1>
            <p>AI-powered document intelligence</p>
          </div>
        </div>

        <div className="backend-status">
          <span
            className={`status-dot ${
              backendOnline ? "online" : "offline"
            }`}
          />

          {backendOnline ? "Backend connected" : "Backend offline"}
        </div>
      </header>

      {/* Main content */}
      <main className="main-content">

        <div className="welcome-section">
          <h2>Chat with your documents</h2>

          <p>
            Upload PDFs, retrieve relevant information
            and get answers using AI.
          </p>
        </div>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        <div className="dashboard-grid">

          {/* Left sidebar */}
          <aside className="sidebar">

            {/* New conversation */}
            <button
              className="new-chat-button"
              onClick={handleNewConversation}
              disabled={asking || loadingConversation}
            >
              <Plus size={18} />
              New conversation
            </button>

            {/* Conversation history */}
            <section className="documents-panel">
              <div className="section-heading">
                <MessageSquare size={19} />
                <h2>Chat history</h2>
              </div>

              {conversations.length === 0 ? (
                <p className="empty-documents">
                  No conversations yet.
                </p>
              ) : (
                conversations.map((conversation) => {
                  const conversationId =
                    conversation.id ?? conversation.conversation_id;

                  return (
                    <button
                      key={conversationId}
                      className={`conversation-item ${
                        activeConversationId === conversationId
                          ? "active"
                          : ""
                      }`}
                      onClick={() =>
                        handleOpenConversation(conversation)
                      }
                      disabled={asking || loadingConversation}
                    >
                      <MessageSquare size={16} />

                      <span>
                        {conversation.title || `Conversation ${conversationId}`}
                      </span>
                    </button>
                  );
                })
              )}
            </section>

            {/* PDF upload */}
            <FileUpload
              onUpload={handleUpload}
              uploading={uploading}
            />

            {/* Processed documents */}
            <section className="documents-panel">
              <div className="section-heading">
                <FileText size={19} />
                <h2>Processed documents</h2>
              </div>

              {uploadedFiles.length === 0 ? (
                <p className="empty-documents">
                  No documents uploaded yet.
                </p>
              ) : (
                uploadedFiles.map((file, index) => (
                  <div
                    className="document-item"
                    key={`${file.filename}-${index}`}
                  >
                    <FileText size={18} />

                    <div>
                      <strong>{file.filename}</strong>

                      <span>
                        {file.pages} pages · {file.chunks} chunks
                      </span>
                    </div>
                  </div>
                ))
              )}
            </section>

            {/* RAG information */}
            <div className="info-card">
              <Activity size={19} />

              <div>
                <strong>RAG enabled</strong>

                <p>
                  Your questions are answered using
                  retrieved PDF content.
                </p>
              </div>
            </div>

          </aside>

          {/* Right chat panel */}
          {loadingConversation ? (
            <div className="chat-loading">
              Loading conversation...
            </div>
          ) : (
            <ChatWindow
              messages={messages}
              onSend={handleSendQuestion}
              asking={asking}
            />
          )}

        </div>
      </main>

      <footer className="app-footer">
        Built with React, FastAPI, LangChain, FAISS and Gemini
      </footer>

    </div>
  );
}

export default App;