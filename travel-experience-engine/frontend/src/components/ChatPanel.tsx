import React, { useState, useRef, useEffect } from 'react';

const PERSONAS = [
  { id: 'trip_planner', name: 'Trip Planner', icon: '🧳', color: '#ff7e5f' },
  { id: 'budget', name: 'Budget Bot', icon: '💰', color: '#feb47b' },
  { id: 'local_guide', name: 'Local Guide', icon: '🗺️', color: '#86a397' },
  { id: 'safety', name: 'Safety Bot', icon: '🚑', color: '#ff4d4d' },
  { id: 'food_culture', name: 'Food & Culture', icon: '🍽️', color: '#ffcc33' },
  { id: 'logistics', name: 'Logistics', icon: '📋', color: '#4facfe' }
];

const ChatPanel: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [selectedPersona, setSelectedPersona] = useState(PERSONAS[0]);
  const [messages, setMessages] = useState<{role: 'user' | 'bot', text: string}[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  const speak = (text: string) => {
    if (isMuted) return;
    const cleanText = text.replace(/\[IMAGE:.*?\]/g, '');
    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.rate = 1.0;
    utterance.pitch = 1.1;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
  };

  useEffect(() => {
    scrollRef.current?.scrollTo(0, scrollRef.current.scrollHeight);
  }, [messages, isOpen]);

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMsg = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', text: userMsg }]);
    setLoading(true);

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          persona: selectedPersona.id,
          message: userMsg,
          history: messages.map(m => ({
            role: m.role === 'user' ? 'user' : 'model',
            parts: [{ text: m.text }]
          }))
        })
      });
      const data = await res.json();
      setMessages(prev => [...prev, { role: 'bot', text: data.response }]);
      speak(data.response);
    } catch (err) {
      setMessages(prev => [...prev, { role: 'bot', text: "Error: AI Grid connection lost." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      {/* Floating Toggle Bubble */}
      <div className={`chat-bubble-toggle ${isOpen ? 'active' : ''}`} onClick={() => setIsOpen(!isOpen)}>
        {isOpen ? '✕' : '✨'}
        <span className="tooltip">Ask an Expert</span>
      </div>

      {/* Floating Chat Panel */}
      <div className={`chat-panel card floating-panel ${isOpen ? 'open' : ''}`}>
        <div className="chat-header">
          <h3>Expert Advice</h3>
          <div className="header-actions">
            <button 
              className={`mute-toggle ${isMuted ? 'muted' : ''}`}
              onClick={() => {
                setIsMuted(!isMuted);
                window.speechSynthesis.cancel();
              }}
            >
              {isMuted ? '🔇' : '🔊'}
            </button>
            <button className="close-btn" onClick={() => setIsOpen(false)}>✕</button>
          </div>
        </div>

        <div className="persona-selector">
          {PERSONAS.map(p => (
            <button 
              key={p.id}
              className={`persona-btn ${selectedPersona.id === p.id ? 'active' : ''}`}
              onClick={() => setSelectedPersona(p)}
              title={p.name}
            >
              <span className="p-icon">{p.icon}</span>
            </button>
          ))}
        </div>

        <div className="chat-messages" ref={scrollRef}>
          {messages.length === 0 && (
            <div className="chat-welcome">
              <span className="welcome-icon">{selectedPersona.icon}</span>
              <h3>I'm your {selectedPersona.name}</h3>
              <p>How can I help with your trip?</p>
            </div>
          )}
          {messages.map((m, i) => (
            <div key={i} className={`message-bubble ${m.role}`}>
              <div className="bubble-content">
                {m.text.split(/(\[IMAGE:.*?\])/g).map((part, index) => {
                  const match = part.match(/\[IMAGE:(.*?)\]/);
                  if (match) {
                    const keyword = match[1].trim();
                    return (
                      <img 
                        key={index}
                        src={`https://loremflickr.com/600/400/${encodeURIComponent(keyword)}`} 
                        alt={keyword}
                        className="chat-embedded-image"
                      />
                    );
                  }
                  return part;
                })}
              </div>
            </div>
          ))}
          {loading && <div className="loading-dots meta-text">Expert is thinking...</div>}
        </div>

        <form className="chat-input" onSubmit={handleSend}>
          <input 
            type="text" 
            placeholder={`Message ${selectedPersona.name}...`} 
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button type="submit" className="primary-btn" disabled={loading}>✦</button>
        </form>
      </div>
    </>
  );
};

export default ChatPanel;
