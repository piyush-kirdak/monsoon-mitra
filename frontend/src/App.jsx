import React, { useState, useRef, useEffect, useCallback } from 'react';

/**
 * Helper to generate a clean, locale-formatted timestamp (e.g., "07:15 PM").
 */
const formatTimestamp = (date = new Date()) => {
  return date.toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit',
  });
};

/**
 * Initial sample preview messages that visually demonstrate the alternating
 * right/left wireframe layout without introducing hallucinated domain facts.
 */
const INITIAL_MESSAGES = [
  {
    id: 'sample-1',
    role: 'user',
    text: 'Hello Moonsoon_mintra',
    timestamp: formatTimestamp(new Date(Date.now() - 180000)),
  },
  {
    id: 'sample-2',
    role: 'assistant',
    text: 'Hi! This is a preview placeholder response. Connect your backend API inside the sendMessage handler to serve live responses here.',
    timestamp: formatTimestamp(new Date(Date.now() - 120000)),
  },
  {
    id: 'sample-3',
    role: 'user',
    text: 'How do I send a query?',
    timestamp: formatTimestamp(new Date(Date.now() - 60000)),
  },
  {
    id: 'sample-4',
    role: 'assistant',
    text: 'Type your message in the box below and press Enter or click the upward arrow button.',
    timestamp: formatTimestamp(new Date()),
  },
];

/**
 * Minimalist raindrop/cloud SVG icon for the header pill.
 */
const MonsoonIcon = () => (
  <svg
    width="22"
    height="22"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="2"
    strokeLinecap="round"
    strokeLinejoin="round"
    aria-hidden="true"
    className="mm-header-icon"
  >
    <path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z" />
    <path d="M8 19v2" />
    <path d="M12 19v3" />
    <path d="M16 19v2" />
  </svg>
);

/**
 * Crisp upward arrow SVG icon for the circular send button.
 */
const ArrowUpIcon = () => (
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

/**
 * Main App Component for Moonsoon_mintra
 */
export default function App() {
  const [messages, setMessages] = useState(INITIAL_MESSAGES);
  const [inputValue, setInputValue] = useState('');
  const [isWaiting, setIsWaiting] = useState(false);

  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);
  const responseTimeoutRef = useRef(null);

  /**
   * Auto-scroll smoothly to the latest message whenever messages or typing state changes.
   */
  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, isWaiting, scrollToBottom]);

  /**
   * Cleanup any pending timeout on unmount to prevent state updates on unmounted component.
   */
  useEffect(() => {
    return () => {
      if (responseTimeoutRef.current) {
        clearTimeout(responseTimeoutRef.current);
      }
    };
  }, []);

  /**
   * Automatically resize the composer textarea height based on its content,
   * capped at 140px for comfortable scrolling on long queries.
   */
  const adjustTextareaHeight = useCallback(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 140)}px`;
  }, []);

  useEffect(() => {
    adjustTextareaHeight();
  }, [inputValue, adjustTextareaHeight]);

  /**
   * Sends the user's message and triggers an honest placeholder response.
   * Replace the simulated timeout block with your real backend API call
   * (e.g., `fetch('/api/chat', { method: 'POST', ... })`).
   */
  const sendMessage = useCallback(() => {
    const trimmedText = inputValue.trim();
    if (!trimmedText || isWaiting) return;

    const userMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      text: trimmedText,
      timestamp: formatTimestamp(),
    };

    // 1. Append user message immediately (right-aligned)
    setMessages((prev) => [...prev, userMessage]);
    setInputValue('');
    setIsWaiting(true);

    // Reset textarea height cleanly after clearing
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.focus();
    }

    // 2. Simulate brief response delay (~500ms) with honest placeholder reply
    // TODO: Wire up your real backend endpoint here:
    //   const res = await fetch('/api/chat', {
    //     method: 'POST',
    //     headers: { 'Content-Type': 'application/json' },
    //     body: JSON.stringify({ message: trimmedText }),
    //   });
    //   const data = await res.json();
    responseTimeoutRef.current = setTimeout(() => {
      const assistantReply = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        text: `Received your query: "${trimmedText}". This is a local placeholder reply—connect your real backend endpoint (e.g., fetch('/api/chat', ...)) inside sendMessage to return live responses.`,
        timestamp: formatTimestamp(),
      };
      setMessages((prev) => [...prev, assistantReply]);
      setIsWaiting(false);
    }, 500);
  }, [inputValue, isWaiting]);

  /**
   * Handle keyboard interactions in the composer textarea:
   * - Enter: send message
   * - Shift + Enter: insert newline
   */
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  /**
   * Clears the conversation feed cleanly and returns focus to the input box.
   */
  const handleClearChat = () => {
    if (responseTimeoutRef.current) {
      clearTimeout(responseTimeoutRef.current);
      responseTimeoutRef.current = null;
    }
    setIsWaiting(false);
    setMessages([]);
    textareaRef.current?.focus();
  };

  const canSend = inputValue.trim().length > 0 && !isWaiting;

  return (
    <>
      <style>{`
        :root {
          /* Calm Monsoon-Inspired Light Palette */
          --mm-bg-outer: #eef3f5;
          --mm-surface: #ffffff;
          --mm-surface-subtle: #f4f7f9;
          --mm-border: #d8e2e8;
          --mm-border-strong: #bccad2;
          --mm-text-primary: #172a33;
          --mm-text-secondary: #536b78;
          --mm-accent: #0f766e;         /* calm rain-teal */
          --mm-accent-hover: #0d625c;
          --mm-accent-active: #0a4f4a;
          --mm-user-bubble: #0f766e;
          --mm-user-text: #ffffff;
          --mm-assistant-bubble: #f1f5f7;
          --mm-assistant-text: #172a33;
          --mm-header-bg: #172a33;      /* deep slate */
          --mm-header-text: #f8fafb;
          --mm-focus-ring: rgba(15, 118, 110, 0.35);
          --mm-shadow-card: 0 12px 36px -12px rgba(23, 42, 51, 0.12);
          --mm-shadow-pill: 0 4px 12px rgba(23, 42, 51, 0.12);
          --mm-radius-pill: 9999px;
          --mm-radius-bubble: 18px;
          --mm-radius-input: 18px;
          --mm-font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        }

        /* Optional dark theme adaptation matching deep monsoon slate */
        @media (prefers-color-scheme: dark) {
          :root {
            --mm-bg-outer: #0d161b;
            --mm-surface: #132026;
            --mm-surface-subtle: #192930;
            --mm-border: #253842;
            --mm-border-strong: #344d59;
            --mm-text-primary: #ebf2f5;
            --mm-text-secondary: #93aab5;
            --mm-accent: #14b8a6;
            --mm-accent-hover: #0d9488;
            --mm-accent-active: #0f766e;
            --mm-user-bubble: #0f766e;
            --mm-user-text: #f8fafb;
            --mm-assistant-bubble: #1b2c35;
            --mm-assistant-text: #ebf2f5;
            --mm-header-bg: #1b2c35;
            --mm-header-text: #f8fafb;
            --mm-focus-ring: rgba(20, 184, 166, 0.4);
            --mm-shadow-card: 0 16px 40px -12px rgba(0, 0, 0, 0.5);
            --mm-shadow-pill: 0 4px 14px rgba(0, 0, 0, 0.35);
          }
        }

        * {
          box-sizing: border-box;
        }

        html,
        body {
          margin: 0;
          padding: 0;
          height: 100%;
          font-family: var(--mm-font);
          background-color: var(--mm-bg-outer);
          color: var(--mm-text-primary);
          -webkit-font-smoothing: antialiased;
        }

        /* Outer viewport wrapper */
        .mm-page {
          display: flex;
          align-items: center;
          justify-content: center;
          min-height: 100dvh;
          height: 100dvh;
          width: 100%;
          padding: 0;
          background-color: var(--mm-bg-outer);
        }

        /* Main single-column chat frame */
        .mm-chat-frame {
          display: flex;
          flex-direction: column;
          width: 100%;
          height: 100dvh;
          background-color: var(--mm-surface);
          overflow: hidden;
          position: relative;
        }

        /* Desktop card framing */
        @media (min-width: 768px) {
          .mm-page {
            padding: 20px;
          }
          .mm-chat-frame {
            max-width: 760px;
            height: calc(100dvh - 40px);
            max-height: 920px;
            border: 1px solid var(--mm-border);
            border-radius: 24px;
            box-shadow: var(--mm-shadow-card);
          }
        }

        /* Top Pill Header */
        .mm-header-wrapper {
          padding: 14px 16px 10px;
          background-color: var(--mm-surface);
          flex-shrink: 0;
          z-index: 10;
        }

        .mm-header-pill {
          display: flex;
          align-items: center;
          justify-content: space-between;
          width: 100%;
          min-height: 52px;
          padding: 8px 14px 8px 20px;
          background-color: var(--mm-header-bg);
          color: var(--mm-header-text);
          border-radius: var(--mm-radius-pill);
          box-shadow: var(--mm-shadow-pill);
        }

        .mm-header-brand {
          display: flex;
          align-items: center;
          gap: 10px;
          min-width: 0;
        }

        .mm-header-icon {
          color: #5eead4;
          flex-shrink: 0;
        }

        .mm-header-title {
          margin: 0;
          font-size: 1.05rem;
          font-weight: 600;
          letter-spacing: 0.01em;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        .mm-clear-btn {
          appearance: none;
          background: rgba(255, 255, 255, 0.1);
          color: var(--mm-header-text);
          border: 1px solid rgba(255, 255, 255, 0.16);
          border-radius: var(--mm-radius-pill);
          padding: 6px 12px;
          font-size: 0.78rem;
          font-weight: 500;
          cursor: pointer;
          transition: background-color 0.18s ease, transform 0.1s ease;
          white-space: nowrap;
        }

        .mm-clear-btn:hover {
          background: rgba(255, 255, 255, 0.2);
        }

        .mm-clear-btn:active {
          transform: scale(0.97);
        }

        .mm-clear-btn:focus-visible {
          outline: 2px solid #5eead4;
          outline-offset: 2px;
        }

        /* Scrollable Message Feed */
        .mm-feed {
          flex: 1;
          overflow-y: auto;
          padding: 16px 16px 20px;
          display: flex;
          flex-direction: column;
          gap: 14px;
          scroll-behavior: smooth;
        }

        @media (min-width: 640px) {
          .mm-feed {
            padding: 20px 24px 24px;
            gap: 16px;
          }
        }

        /* Subtle custom scrollbar */
        .mm-feed::-webkit-scrollbar {
          width: 6px;
        }
        .mm-feed::-webkit-scrollbar-track {
          background: transparent;
        }
        .mm-feed::-webkit-scrollbar-thumb {
          background-color: var(--mm-border-strong);
          border-radius: 9999px;
        }

        /* Empty state when chat is cleared */
        .mm-empty-state {
          margin: auto;
          text-align: center;
          max-width: 340px;
          padding: 24px;
          color: var(--mm-text-secondary);
        }
        .mm-empty-state p {
          margin: 8px 0 0;
          font-size: 0.9rem;
          line-height: 1.5;
        }

        /* Message Row Alignment */
        .mm-message-row {
          display: flex;
          flex-direction: column;
          max-width: 82%;
          animation: mm-fade-slide-up 0.22s ease-out both;
        }

        @media (min-width: 640px) {
          .mm-message-row {
            max-width: 74%;
          }
        }

        .mm-message-row.user {
          align-self: flex-end;
          align-items: flex-end;
        }

        .mm-message-row.assistant {
          align-self: flex-start;
          align-items: flex-start;
        }

        /* Message Bubbles */
        .mm-bubble {
          padding: 12px 16px;
          border-radius: var(--mm-radius-bubble);
          font-size: 0.95rem;
          line-height: 1.5;
          white-space: pre-wrap;
          overflow-wrap: anywhere;
          word-break: break-word;
        }

        .mm-bubble.user {
          background-color: var(--mm-user-bubble);
          color: var(--mm-user-text);
          border-bottom-right-radius: 6px;
        }

        .mm-bubble.assistant {
          background-color: var(--mm-assistant-bubble);
          color: var(--mm-assistant-text);
          border: 1px solid var(--mm-border);
          border-bottom-left-radius: 6px;
        }

        .mm-timestamp {
          font-size: 0.7rem;
          color: var(--mm-text-secondary);
          margin-top: 5px;
          padding: 0 4px;
          user-select: none;
        }

        /* Typing indicator dots */
        .mm-typing-bubble {
          display: inline-flex;
          align-items: center;
          gap: 5px;
          padding: 14px 18px;
          background-color: var(--mm-assistant-bubble);
          border: 1px solid var(--mm-border);
          border-radius: var(--mm-radius-bubble);
          border-bottom-left-radius: 6px;
        }

        .mm-dot {
          width: 7px;
          height: 7px;
          border-radius: 50%;
          background-color: var(--mm-text-secondary);
          animation: mm-bounce 1.2s infinite ease-in-out;
        }
        .mm-dot:nth-child(2) {
          animation-delay: 0.16s;
        }
        .mm-dot:nth-child(3) {
          animation-delay: 0.32s;
        }

        /* Bottom Composer Bar */
        .mm-composer-bar {
          display: flex;
          align-items: flex-end;
          gap: 12px;
          padding: 12px 16px 16px;
          background-color: var(--mm-surface);
          border-top: 1px solid var(--mm-border);
          flex-shrink: 0;
        }

        @media (min-width: 640px) {
          .mm-composer-bar {
            padding: 14px 20px 18px;
          }
        }

        .mm-input-wrapper {
          flex: 1;
          display: flex;
          background-color: var(--mm-surface-subtle);
          border: 1.5px solid var(--mm-border);
          border-radius: var(--mm-radius-input);
          transition: border-color 0.18s ease, box-shadow 0.18s ease;
        }

        .mm-input-wrapper:focus-within {
          border-color: var(--mm-accent);
          box-shadow: 0 0 0 3px var(--mm-focus-ring);
        }

        .mm-textarea {
          width: 100%;
          min-height: 46px;
          max-height: 140px;
          padding: 12px 16px;
          border: none;
          background: transparent;
          color: var(--mm-text-primary);
          font-family: inherit;
          font-size: 0.95rem;
          line-height: 1.4;
          resize: none;
          overflow-y: auto;
        }

        .mm-textarea::placeholder {
          color: var(--mm-text-secondary);
        }

        .mm-textarea:focus {
          outline: none;
        }

        /* Circular Upward Arrow Send Button */
        .mm-send-btn {
          width: 48px;
          height: 48px;
          border-radius: 50%;
          border: none;
          background-color: var(--mm-accent);
          color: #ffffff;
          display: inline-flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
          cursor: pointer;
          transition: background-color 0.18s ease, transform 0.12s ease, opacity 0.18s ease;
          box-shadow: 0 4px 10px rgba(15, 118, 110, 0.28);
        }

        .mm-send-btn:hover:not(:disabled) {
          background-color: var(--mm-accent-hover);
          transform: translateY(-1px);
        }

        .mm-send-btn:active:not(:disabled) {
          background-color: var(--mm-accent-active);
          transform: scale(0.95);
        }

        .mm-send-btn:focus-visible {
          outline: 2px solid var(--mm-accent);
          outline-offset: 3px;
        }

        .mm-send-btn:disabled {
          opacity: 0.42;
          cursor: not-allowed;
          box-shadow: none;
        }

        /* Animations */
        @keyframes mm-fade-slide-up {
          from {
            opacity: 0;
            transform: translateY(8px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        @keyframes mm-bounce {
          0%, 80%, 100% {
            transform: scale(0.75);
            opacity: 0.5;
          }
          40% {
            transform: scale(1);
            opacity: 1;
          }
        }

        /* Screen-reader only utility */
        .sr-only {
          position: absolute;
          width: 1px;
          height: 1px;
          padding: 0;
          margin: -1px;
          overflow: hidden;
          clip: rect(0, 0, 0, 0);
          white-space: nowrap;
          border: 0;
        }
      `}</style>

      <div className="mm-page">
        <main className="mm-chat-frame" aria-label="Moonsoon_mintra chat application">
          {/* Top Pill Header */}
          <header className="mm-header-wrapper">
            <div className="mm-header-pill">
              <div className="mm-header-brand">
                <MonsoonIcon />
                <h1 className="mm-header-title">Moonsoon_mintra</h1>
              </div>

              {messages.length > 0 && (
                <button
                  type="button"
                  onClick={handleClearChat}
                  className="mm-clear-btn"
                  aria-label="Clear chat history"
                >
                  Clear chat
                </button>
              )}
            </div>
          </header>

          {/* Scrollable Message Feed */}
          <section
            className="mm-feed"
            role="log"
            aria-live="polite"
            aria-relevant="additions"
            aria-label="Conversation messages"
          >
            {messages.length === 0 && !isWaiting ? (
              <div className="mm-empty-state">
                <MonsoonIcon />
                <p>No messages yet. Type a query below to start the conversation.</p>
              </div>
            ) : (
              messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`mm-message-row ${msg.role}`}
                >
                  <div className={`mm-bubble ${msg.role}`}>
                    {msg.text}
                  </div>
                  <span className="mm-timestamp" aria-label={`Sent at ${msg.timestamp}`}>
                    {msg.timestamp}
                  </span>
                </div>
              ))
            )}

            {/* Minimal 3-dot typing indicator on the left while awaiting response */}
            {isWaiting && (
              <div className="mm-message-row assistant" aria-label="Assistant is typing">
                <div className="mm-typing-bubble">
                  <span className="mm-dot" />
                  <span className="mm-dot" />
                  <span className="mm-dot" />
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </section>

          {/* Fixed Bottom Composer Bar */}
          <footer className="mm-composer-bar">
            <div className="mm-input-wrapper">
              <label htmlFor="mm-message-input" className="sr-only">
                Message
              </label>
              <textarea
                id="mm-message-input"
                ref={textareaRef}
                className="mm-textarea"
                rows={1}
                placeholder="Message"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyDown={handleKeyDown}
                aria-label="Type your message"
              />
            </div>

            <button
              type="button"
              onClick={sendMessage}
              disabled={!canSend}
              className="mm-send-btn"
              aria-label="Send message"
              title="Send message"
            >
              <ArrowUpIcon />
            </button>
          </footer>
        </main>
      </div>
    </>
  );
}