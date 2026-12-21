
import { useState, useRef, useEffect, useCallback } from "react";
import "./App.css";

function formatTimestamp(date = new Date()) {
  return date.toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function MonsoonIcon() {
  return (
    <svg
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z" />
      <path d="M8 19v2" />
      <path d="M12 19v3" />
      <path d="M16 19v2" />
    </svg>
  );
}

function ArrowUpIcon() {
  return (
    <svg
      width="20"
      height="20"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M12 19V5" />
      <path d="m5 12 7-7 7 7" />
    </svg>
  );
}

function App() {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState("");
  const [isWaiting, setIsWaiting] = useState(false);

  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  // Auto scroll to latest message
  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, isWaiting, scrollToBottom]);

  // Auto resize textarea
  const adjustTextareaHeight = useCallback(() => {
    const textarea = textareaRef.current;

    if (!textarea) return;

    textarea.style.height = "auto";
    textarea.style.height = `${Math.min(
      textarea.scrollHeight,
      140
    )}px`;
  }, []);

  useEffect(() => {
    adjustTextareaHeight();
  }, [inputValue, adjustTextareaHeight]);

  // Backend API integration
  const sendMessage = useCallback(async () => {
    const trimmedText = inputValue.trim();

    if (!trimmedText || isWaiting) return;

    const userMessage = {
      id: `user-${Date.now()}`,
      role: "user",
      text: trimmedText,
      timestamp: formatTimestamp(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputValue("");
    setIsWaiting(true);

    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.focus();
    }

    try {
      const response = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: trimmedText,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
      }

      const assistantReply = {
        id: `assistant-${Date.now()}`,
        role: "assistant",
        text: data.answer,
        source_type: data.source_type,
        sources: data.sources || [],
        weather_timestamp: data.timestamp,
        timestamp: formatTimestamp(),
      };

      setMessages((prev) => [...prev, assistantReply]);

    } catch (error) {
      console.error("API Error:", error);

      setMessages((prev) => [
        ...prev,
        {
          id: `error-${Date.now()}`,
          role: "assistant",
          text: `Sorry, I couldn't connect to Monsoon Mitra. ${error.message}`,
          timestamp: formatTimestamp(),
        },
      ]);

    } finally {
      setIsWaiting(false);
    }
  }, [inputValue, isWaiting]);

  // Enter to send message
  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  }

  // Clear chat
  function handleClearChat() {
    setMessages([]);
    setInputValue("");

    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.focus();
    }
  }

  const canSend = inputValue.trim().length > 0 && !isWaiting;

  return (
    <div className="mm-page">

      <main className="mm-chat-frame">

        {/* Header */}
        <header className="mm-header-wrapper">
          <div className="mm-header-pill">

            <div className="mm-header-brand">
              <MonsoonIcon />

              <h1 className="mm-header-title">
                Monsoon Mitra
              </h1>
            </div>

            <button
              className="mm-clear-btn"
              onClick={handleClearChat}
              disabled={messages.length === 0 || isWaiting}
            >
              Clear chat
            </button>

          </div>
        </header>

        {/* Chat Messages */}
        <section
          className="mm-feed"
          role="log"
          aria-live="polite"
          aria-label="Conversation messages"
        >

          {messages.length === 0 && !isWaiting && (
            <div className="mm-empty-state">

              <MonsoonIcon />

              <h2>Welcome to Monsoon Mitra 🌧️</h2>

              <p>
                Your AI-powered rainfall safety assistant.
                Ask me about floods, heavy rainfall,
                weather conditions and safety precautions.
              </p>

            </div>
          )}

          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`mm-message-row ${msg.role}`}
            >

              <div className={`mm-bubble ${msg.role}`}>
                {msg.text}
              </div>

              {/* RAG Source Type */}
              {msg.role === "assistant" && msg.source_type && (
                <div className="mm-timestamp">
                  Source: {msg.source_type.toUpperCase()}
                </div>
              )}

              {/* RAG Sources */}
              {msg.role === "assistant" &&
                msg.sources?.length > 0 && (
                  <div className="mm-timestamp">
                    <strong>Sources:</strong>

                    {msg.sources.map((source, index) => (
                      <div key={index}>
                        {source.title} — Page {source.page ?? "N/A"}
                      </div>
                    ))}
                  </div>
                )}

              {/* Weather Timestamp */}
              {msg.role === "assistant" &&
                msg.weather_timestamp && (
                  <div className="mm-timestamp">
                    Weather observed: {msg.weather_timestamp}
                  </div>
                )}

              <span className="mm-timestamp">
                {msg.timestamp}
              </span>

            </div>
          ))}

          {/* Typing Animation */}
          {isWaiting && (
            <div className="mm-message-row assistant">

              <div className="mm-typing-bubble">
                <span className="mm-dot"></span>
                <span className="mm-dot"></span>
                <span className="mm-dot"></span>
              </div>

            </div>
          )}

          <div ref={messagesEndRef} />

        </section>

        {/* Bottom Input Area */}
        <footer className="mm-composer-bar">

          <div className="mm-input-wrapper">

            <textarea
              ref={textareaRef}
              className="mm-textarea"
              placeholder="Ask Monsoon Mitra a question..."
              value={inputValue}
              onChange={(event) =>
                setInputValue(event.target.value)
              }
              onKeyDown={handleKeyDown}
              rows={1}
              disabled={isWaiting}
            />

          </div>

          <button
            className="mm-send-btn"
            onClick={sendMessage}
            disabled={!canSend}
            aria-label="Send message"
          >
            <ArrowUpIcon />
          </button>

        </footer>

      </main>

    </div>
  );
}

export default App;
