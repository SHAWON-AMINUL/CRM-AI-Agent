import { useState } from 'react';
import './App.css';

function App() {
  // State to hold the array of chat messages
  const [messages, setMessages] = useState([
    { id: 1, text: "Hello! How can I help you with your CRM today?", sender: "bot" }
  ]);

  // State to hold the current input text typed by the user
  const [inputText, setInputText] = useState("");
  // State to track loading state while waiting for backend response
  const [isLoading, setIsLoading] = useState(false);

  // Function to handle sending a new message to FastAPI backend
  const handleSendMessage = async (e) => {
    e.preventDefault(); // Prevent full page reload on form submit

    // Don't send empty messages or send while loading
    if (!inputText.trim() || isLoading) return;

    const userText = inputText.trim();

    // Create a new user message object
    const userMessage = {
      id: Date.now(),
      text: userText,
      sender: "user"
    };

    // Append user message immediately and clear input
    setMessages((prevMessages) => [...prevMessages, userMessage]);
    setInputText("");
    setIsLoading(true);

    try {
      // Send message to FastAPI backend
      const response = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ message: userText })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Append bot response from backend
      const botMessage = {
        id: Date.now() + 1,
        text: data.response,
        sender: "bot"
      };

      setMessages((prevMessages) => [...prevMessages, botMessage]);
    } catch (error) {
      console.error("Error communicating with backend:", error);
      const errorMessage = {
        id: Date.now() + 1,
        text: "Error: Could not connect to backend server.",
        sender: "bot"
      };
      setMessages((prevMessages) => [...prevMessages, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="chat-header">
        <h1>CRM AI Agent</h1>
        <span className="status-badge">Phase 3: Connected</span>
      </header>

      <main className="chat-window">
        <div className="message-list">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`message-bubble ${message.sender}`}
            >
              <div className="message-text">{message.text}</div>
            </div>
          ))}
          {isLoading && (
            <div className="message-bubble bot loading">
              <div className="message-text">Thinking...</div>
            </div>
          )}
        </div>
      </main>

      <footer className="chat-footer">
        <form className="input-form" onSubmit={handleSendMessage}>
          <input
            type="text"
            className="chat-input"
            placeholder="Type a message..."
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            disabled={isLoading}
          />
          <button type="submit" className="send-button" disabled={isLoading}>
            {isLoading ? "..." : "Send"}
          </button>
        </form>
      </footer>
    </div>
  );
}

export default App;

