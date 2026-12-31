
import { Bot, User, FileText } from "lucide-react";

function Message({ message }) {
  const isUser = message.role === "user";

  return (
    <div className={`message-row ${isUser ? "user-row" : "assistant-row"}`}>
      <div className={`message-avatar ${isUser ? "user-avatar" : "bot-avatar"}`}>
        {isUser ? <User size={18} /> : <Bot size={19} />}
      </div>

      <div className="message-content">
        <div className="message-author">
          {isUser ? "You" : "PDF Assistant"}
        </div>

        <div className="message-bubble">
          {message.content}
        </div>

        {!isUser && message.sources?.length > 0 && (
          <div className="sources">
            <h4>
              <FileText size={15} />
              Sources
            </h4>

            {message.sources.map((source, index) => (
              <div className="source-item" key={index}>
                <FileText size={15} />

                <div>
                  <strong>{source.filename}</strong>
                  <span>Page {source.page}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default Message;
