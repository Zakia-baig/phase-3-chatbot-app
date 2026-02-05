import React, { useRef, useEffect } from 'react';

const ChatContainer = ({ messages, isLoading, getTextDirection }) => {
  const scrollRef = useRef(null);

  // Auto-scroll to latest message whenever messages array updates
  useEffect(() => {
    // Use requestAnimationFrame to ensure DOM is updated before scrolling
    requestAnimationFrame(() => {
      if (scrollRef.current) {
        scrollRef.current.scrollIntoView({ behavior: 'smooth' });
      }
    });
  }, [messages]);

  return (
    <div className="chat-container">
      {messages.map((msg, index) => (
        <div
          key={msg.id}
          className={`message-bubble ${msg.sender === 'user' ? 'user-message' : 'assistant-message'}`}
          style={{
            direction: getTextDirection(msg.text),
            textAlign: getTextDirection(msg.text) === 'rtl' ? 'right' : 'left',
          }}
        >
          <div className="sender-info">
            <span style={{ fontSize: '20px' }}>
              {msg.sender === 'user' ? '👤 You' : '🤖 Assistant'}
            </span>
          </div>
          <div className="message-text">
            {msg.text}
          </div>
          <div className="timestamp">
            {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </div>
        </div>
      ))}

      {isLoading && (
        <div
          className="message-bubble assistant-message"
          style={{
            direction: 'ltr', // Loading indicator should always be LTR
            textAlign: 'left',
          }}
        >
          <div className="sender-info">
            <span style={{ fontSize: '20px' }}>🤖 Assistant</span>
          </div>
          <div className="loading-indicator">
            <div className="loading-dot"></div>
            <div className="loading-dot"></div>
            <div className="loading-dot"></div>
          </div>
        </div>
      )}
      <div ref={scrollRef} style={{ height: '1px', visibility: 'hidden' }} />
    </div>
  );
};

export default ChatContainer;