
import { useState, useRef, useEffect } from "react";
import { Send, Bot, LoaderCircle } from "lucide-react";
import Message from "./Message";

function ChatWindow({ messages, onSend, asking }) {
  const [question, setQuestion] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, asking]);

  function handleSubmit(event) {
    event.preventDefault();

    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || asking) return;

    onSend(trimmedQuestion);
    setQuestion("");
  }

  return (
    <section className="chat-panel">
      <div className="chat-heading">
        <div className="chat-heading-icon">
          <Bot size={22} />
        </div>

        <div>
          <h2>Ask your documents</h2>
          <p>Get answers based on your uploaded PDFs</p>
        </div>
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="empty-chat">
            <Bot size={42} />

            <h3>How can I help you?</h3>

            <p>
              Upload your PDF documents and ask questions
              about their content.
            </p>
          </div>
        )}

        {messages.map((message, index) => (
          <Message
            key={index}
            message={message}
          />
        ))}

        {asking && (
          <div className="thinking-indicator">
            <LoaderCircle size={18} className="spinner" />
            Searching documents and generating an answer...
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <form className="chat-input-area" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Ask something about your PDFs..."
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          disabled={asking}
        />

        <button
          type="submit"
          className="send-button"
          disabled={asking || !question.trim()}
          aria-label="Send question"
        >
          <Send size={19} />
        </button>
      </form>
    </section>
  );
}

export default ChatWindow;
