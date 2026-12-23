
import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

function App() {
  const [isOpen, setIsOpen] = useState(false);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const chatBodyRef = useRef(null);

  const [messages, setMessages] = useState([
    {
      sender: "bot",
      text: "Hello! Welcome to the Business Platform Assistant. I'm here to help you understand the platform, its features, and its available functions. What would you like to know?",
    },
  ]);

  const suggestions = [
    "What can you help me with?",
    "What is the purpose of Streams?",
    "What can I do in Scripts Configuration?",
    "What's the difference between Campaigns and Trigger Dispatching?",
  ];

  useEffect(() => {
    if (chatBodyRef.current) {
      chatBodyRef.current.scrollTop =
        chatBodyRef.current.scrollHeight;
    }
  }, [messages, loading, isOpen]);

  async function askAssistant(userMessage) {
    if (!userMessage.trim() || loading) return;

    setMessages((prev) => [
      ...prev,
      { sender: "user", text: userMessage },
    ]);

    setMessage("");
    setLoading(true);

    try {
      const response = await fetch("http://127.0.0.1:5000/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ message: userMessage }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Something went wrong.");
      }

      setMessages((prev) => [
        ...prev,
        { sender: "bot", text: data.answer },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          text:
            error.message ||
            "Unable to connect to the assistant. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function sendMessage(e) {
    e.preventDefault();
    askAssistant(message.trim());
  }

  return (
    <div className="app">
      {!isOpen && (
        <button
          className="chat-toggle"
          onClick={() => setIsOpen(true)}
          aria-label="Open chat"
        >
          <span className="chat-icon">✦</span>
          <span>Ask Assistant</span>
        </button>
      )}

      {isOpen && (
        <div className="chat-window">
          <div className="chat-header">
            <div className="header-info">
              <div className="bot-avatar">V</div>

              <div className="header-text">
                <h3>Vodafone Business Assistant</h3>
              </div>
            </div>

            <button
              className="close-button"
              onClick={() => setIsOpen(false)}
              aria-label="Close chat"
            >
              ×
            </button>
          </div>

          <div className="chat-body" ref={chatBodyRef}>
            <div className="date-label">TODAY</div>

            {messages.map((msg, index) => (
              <div
                key={index}
                className={`message-row ${msg.sender}`}
              >
                {msg.sender === "bot" && (
                  <div className="message-avatar">V</div>
                )}

                <div className="message-bubble">
                  {msg.sender === "bot" ? (
                    <ReactMarkdown>
                      {msg.text.replace(/&#x20;/g, " ")}
                    </ReactMarkdown>
                  ) : (
                    msg.text
                  )}
                </div>
              </div>
            ))}

            {messages.length === 1 && !loading && (
              <div className="suggestions">
                <p>Here are a few things you can ask:</p>

                {suggestions.map((suggestion, index) => (
                  <button
                    key={index}
                    className="suggestion-button"
                    onClick={() => askAssistant(suggestion)}
                  >
                    {suggestion}
                    <span>›</span>
                  </button>
                ))}
              </div>
            )}

            {loading && (
              <div className="message-row bot">
                <div className="message-avatar">V</div>

                <div
                  className="message-bubble typing-indicator"
                  aria-label="Assistant is typing"
                >
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            )}
          </div>

          <form className="chat-input-area" onSubmit={sendMessage}>
            <input
              type="text"
              placeholder="Ask me anything about the platform..."
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              disabled={loading}
            />

            <button
              type="submit"
              disabled={loading || !message.trim()}
              aria-label="Send message"
            >
              ➤
            </button>
          </form>

          <div className="chat-footer">
            Vodafone Business Platform Assistant
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
