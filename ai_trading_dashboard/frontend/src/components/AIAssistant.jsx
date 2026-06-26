import { useEffect, useState, useRef } from 'react';
import { format } from 'date-fns';
import { Bot, Send } from 'lucide-react';

// eslint-disable-next-line react/prop-types
export default function AIAssistant({ taData, currentPrice }) {
  const [loading, setLoading] = useState(false);
  const [userInput, setUserInput] = useState("");
  const [lastAnalysisTime, setLastAnalysisTime] = useState(0);
  const scrollRef = useRef(null);
  const [messages, setMessages] = useState([
    {
      id: 1,
      time: new Date(),
      text: "Hệ thống đã sẵn sàng. Bạn có thể hỏi tôi bất cứ điều gì về BTC/USDT!",
      type: "neutral",
      tags: ["System", "Live"]
    }
  ]);

  const fetchAIAnalysis = async () => {
    if (loading || !taData) return;
    
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          symbol: "BTC/USDT",
          price: currentPrice,
          rsi: taData.rsi,
          macd: taData.macd,
          macd_signal: taData.macd_signal
        })
      });
      
      const data = await response.json();
      
      const newMsg = {
        id: Date.now(),
        time: new Date(),
        text: data.analysis,
        type: data.analysis.includes("Lỗi") ? "danger" : "success",
        tags: ["Gemma_Analysis", "RealTime"]
      };
      
      setMessages(prev => [...prev, newMsg].slice(-20));
      setLastAnalysisTime(Date.now());
    } catch (error) {
      console.error("AI Fetch Error:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!userInput.trim() || loading || !taData) return;

    const userMsg = {
      id: Date.now(),
      time: new Date(),
      text: userInput,
      type: "user",
      tags: ["User_Query"]
    };

    setMessages(prev => [...prev, userMsg]);
    const question = userInput;
    setUserInput("");
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: question,
          symbol: "BTC/USDT",
          price: currentPrice,
          rsi: taData.rsi,
          macd: taData.macd,
          macd_signal: taData.macd_signal
        })
      });

      const data = await response.json();
      
      const aiReply = {
        id: Date.now() + 1,
        time: new Date(),
        text: data.reply,
        type: "success",
        tags: ["Gemma_Response"]
      };

      setMessages(prev => [...prev, aiReply]);
    } catch (error) {
      console.error("Chat Error:", error);
    } finally {
      setLoading(false);
    }
  };

  // Tự động phân tích mỗi 60 giây nếu có dữ liệu mới
  useEffect(() => {
    const now = Date.now();
    if (now - lastAnalysisTime > 60000) {
      fetchAIAnalysis();
    }
  }, [taData]);

  // Cuộn xuống dưới khi có tin nhắn mới
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  return (
    <div className="glass-panel ai-sidebar" style={{ height: '100%' }}>
      <div className="ai-header">
        <div className={`ai-icon-pulse ${loading ? 'loading' : ''}`} />
        <Bot size={22} className={loading ? 'text-muted' : 'text-up'} />
        <h3 style={{ marginLeft: 8, fontSize: 16 }}>Gemma AI Analyst</h3>
        <button 
          onClick={fetchAIAnalysis} 
          disabled={loading}
          className="refresh-btn"
          style={{ marginLeft: 'auto', background: 'none', border: 'none', color: '#8B94A6', cursor: 'pointer' }}
        >
          {loading ? "..." : "🔄"}
        </button>
      </div>
      
      <div className="ai-feed" ref={scrollRef}>
        {messages.map(msg => (
          <div key={msg.id} className={`ai-message ${msg.type}`}>
            <div className="ai-message-time">
              {format(msg.time, 'HH:mm:ss')} • {msg.type === 'user' ? 'Bạn' : 'Trợ lý AI'}
            </div>
            <div className="ai-message-text">{msg.text}</div>
            <div className="ai-message-tags">
              {msg.tags.map(tag => (
                <span key={tag} className="ai-tag">#{tag}</span>
              ))}
            </div>
          </div>
        ))}
      </div>

      <form className="chat-input-area" onSubmit={handleSendMessage}>
        <input 
          type="text" 
          placeholder="Hỏi AI về xu hướng..." 
          value={userInput}
          onChange={(e) => setUserInput(e.target.value)}
          disabled={loading}
        />
        <button type="submit" disabled={loading || !userInput.trim()}>
          <Send size={18} />
        </button>
      </form>
    </div>
  );
}
