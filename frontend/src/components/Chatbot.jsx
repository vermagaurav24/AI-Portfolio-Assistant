
import { useEffect, useRef, useState } from "react";
import { Send, Bot, User } from "lucide-react";
import { sendChatMessage } from "../services/chatService";

function Chatbot() {
  const [userId] = useState(
    () => `visitor_${crypto.randomUUID()}`
  );

  const [message, setMessage] = useState("");
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const chatMessagesRef = useRef(null);

useEffect(() => {
  const chatContainer = chatMessagesRef.current;

  if (chatContainer) {
    chatContainer.scrollTo({
      top: chatContainer.scrollHeight,
      behavior: "smooth",
    });
  }
}, [history, loading]);

  
const handleSend = async (e) => {
  e.preventDefault();

  const userMessage = message.trim();

  if (!userMessage || loading) return;

  const updatedHistory = [
    ...history,
    { role: "user", content: userMessage },
    { role: "assistant", content: "" },
  ];

  setHistory(updatedHistory);
  setMessage("");
  setLoading(true);

  try {
    await sendChatMessage(
      userMessage,
      userId,
      history,
      (token) => {
        setHistory((previous) => {
          const updated = [...previous];
          const lastIndex = updated.length - 1;

          updated[lastIndex] = {
            ...updated[lastIndex],
            content: updated[lastIndex].content + token,
          };

          return updated;
        });
      }
    );
  } catch (error) {
    setHistory((previous) => {
      const updated = [...previous];
      const lastIndex = updated.length - 1;

      updated[lastIndex] = {
        ...updated[lastIndex],
        content: "Sorry, something went wrong. Please try again.",
      };

      return updated;
    });
  } finally {
    setLoading(false);
  }
};


  return (
    <div className="chatbot-window">
      <div className="chatbot-header">
        <div className="chatbot-heading">
          <div className="bot-avatar">
            <Bot size={23} />
          </div>

          <div>
            <h3>AI Portfolio Assistant</h3>
            <span>Ask me anything about my portfolio</span>
          </div>
        </div>

      <span className={`online-indicator ${loading ? "connecting" : ""}`}>
        {loading ? "Connecting..." : "Ready to chat"}
      </span>
      </div>

      <div className="chatbot-messages" ref={chatMessagesRef}>
        {history.length === 0 && (
          <div className="chat-welcome">
            <Bot size={35} />
            <h3>Hello! 👋</h3>
            <p>
              Welcome to my portfolio!
              Ask me about my skills, projects,git commit -m "Improve frontend loading and backend connection handling"
              experience, or anything else.
            </p>
          </div>
        )}

        {history.map((item, index) => (
          <div
            key={index}
            className={`chat-message ${item.role}`}
          >
            {item.role === "assistant" ? (
              <Bot size={18} />
            ) : (
              <User size={18} />
            )}

            <p>{item.content}</p>
          </div>
        ))}

        {loading && history[history.length - 1]?.content === "" && (
            <div className="chat-loading">
                Assistant is typing...
            </div>
        )}


      </div>

      <form className="chatbot-input" onSubmit={handleSend}>
        <input
          type="text"
          placeholder="Ask me something..."
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          disabled={loading}
        />

        <button
          type="submit"
          disabled={loading || !message.trim()}
          aria-label="Send message"
        >
          <Send size={19} />
        </button>
      </form>

      <div className="chatbot-footer">
        Powered by AI
      </div>
    </div>
  );
}

export default Chatbot;
