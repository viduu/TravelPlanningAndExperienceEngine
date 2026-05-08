import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useBooking } from '../contexts/BookingContext';
import './ClaudeBot.css';

interface Message {
  role: 'user' | 'bot';
  text: string;
  ts: number;
}

const QUICK_PROMPTS = [
  '✈️ Best time to book flights?',
  '🏨 What makes a 5-star hotel?',
  '💰 How to save on travel?',
  '🗺️ Visa requirements for my destination?',
  '🌤️ When is the best season to visit?',
  '🎒 What should I pack?',
];

// Rich offline fallback responses
const OFFLINE_RESPONSES: Record<string, string> = {
  flight: `Great question about flights! ✈️ Here are my top tips:

**Best time to book:**
- International: 6-8 weeks ahead
- Domestic: 3-4 weeks ahead
- Avoid booking on Fridays/Sundays (most expensive)

**Money-saving hacks:**
- Use incognito mode when searching
- Tuesday/Wednesday departures are cheapest
- Set fare alerts on Google Flights
- Consider nearby airports

**Class comparison:**
- Economy: Budget-friendly, perfect for short hauls
- Premium Economy: 40% more legroom, worth it for 6h+
- Business: Lie-flat seats, better sleep on long-hauls

Want me to help you find the best route? 🌍`,

  hotel: `Finding the perfect hotel! 🏨 Here's what you need to know:

**Star rating reality check:**
- ⭐⭐⭐ = Comfortable, clean, good value
- ⭐⭐⭐⭐ = Great amenities, excellent service
- ⭐⭐⭐⭐⭐ = World-class experience

**Booking tips:**
- Check-in: Book directly with hotel for best rates/upgrades
- Timing: 3-4 weeks before for best balance
- Always read cancellation policy before booking

**Location matters more than stars:**
- City center = pay premium, save on transport
- Near airport = great for early departures only
- Beach area = check if "beachfront" is literal

**Pro tip:** Rate of 8.5+ on Booking.com = genuinely excellent. Under 7.5? Keep looking. 😉`,

  money: `Let's talk travel budgeting! 💰

**Average daily budgets:**
- Budget traveler: $50-80/day (hostels, street food)
- Mid-range: $100-200/day (hotels, restaurants)
- Luxury: $300+/day (five-stars, fine dining)

**Top money-saving secrets:**
1. Eat where locals eat (avoid tourist zones)
2. Use public transport like a local
3. Buy a local SIM card — save 80% vs roaming
4. Book activities directly, not through hotel
5. Travel shoulder season (May-June, Sep-Oct)

**Currency tips:**
- Always pay in local currency (avoid DCC)
- Use ATMs at banks, not airports (lower fees)
- Notify your bank before traveling!

Shall I break down costs for your specific destination? 🎯`,

  visa: `Visa info — super important! 🛂

**General rules:**
- US/EU/UK passports: visa-free to 180+ countries
- Passport must be valid 6+ months after return date
- Always check the OFFICIAL embassy website

**Common visa types:**
- Visa-Free: Just show up with your passport
- Visa on Arrival: Get it at the airport (have $30-50 USD cash ready)
- eVisa: Apply online, 24-72h processing
- Embassy Visa: Apply weeks/months in advance

**Documents typically needed:**
- Return flight ticket
- Hotel booking confirmation
- Travel insurance
- Bank statements (3 months)
- Sufficient funds proof

⚠️ **Always verify** current requirements — visa rules change frequently. I'd double-check at your country's foreign affairs website or the destination's official embassy site.

What's your destination? I can give more specific guidance! 🌍`,

  packing: `Packing masterclass! 🎒

**Universal packing list:**

Essential docs:
- Passport + 2 photocopies
- Travel insurance documents
- Emergency contacts card

Tech:
- Universal adapter
- Power bank (10,000mAh+)
- Noise-canceling headphones (for long flights)

Health:
- Basic first aid kit
- Any prescription meds + extra supply
- Rehydration sachets (lifesaver!)

Clothing rule: "Lay out everything you want to pack, then put half back." 😄

**Rolling vs folding:** Roll t-shirts and casual wear, fold formal clothes

**Liquids rule (carry-on):**
- Max 100ml per container
- Must fit in 1 quart/1L clear bag

**Pro tip:** Pack one empty bag for shopping — you'll thank me later! 🛍️`,

  default: `Hey there, I'm ARIA — your AI travel concierge! 🌍✨

I can help you with:
- ✈️ **Flight tips** — best time to book, airline comparisons, hidden fees
- 🏨 **Hotel advice** — how to choose, negotiate upgrades, loyalty programs
- 🎯 **Activity recommendations** — what's worth it, what to skip
- 💰 **Budgeting** — real costs, money-saving hacks, tipping customs
- 🛂 **Visas & documents** — requirements, processing times, tips
- 🌤️ **Best time to visit** — weather, crowds, seasonal events
- 🎒 **Packing guides** — what to bring, airline restrictions

Just ask me anything — even "Is it worth going to [destination]?" or "How do I find the best local food?"

What's your travel question? 🗺️`
};

function getOfflineResponse(msg: string): string {
  const lower = msg.toLowerCase();
  if (lower.includes('flight') || lower.includes('plane') || lower.includes('airline')) return OFFLINE_RESPONSES.flight;
  if (lower.includes('hotel') || lower.includes('stay') || lower.includes('accommodation')) return OFFLINE_RESPONSES.hotel;
  if (lower.includes('money') || lower.includes('budget') || lower.includes('cost') || lower.includes('cheap') || lower.includes('save')) return OFFLINE_RESPONSES.money;
  if (lower.includes('visa') || lower.includes('passport') || lower.includes('document')) return OFFLINE_RESPONSES.visa;
  if (lower.includes('pack') || lower.includes('luggage') || lower.includes('bag')) return OFFLINE_RESPONSES.packing;
  return OFFLINE_RESPONSES.default;
}

const ClaudeBot: React.FC = () => {
  const { destination, bookings } = useBooking();
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const [isWaving, setIsWaving] = useState(false);
  const [hasGreeted, setHasGreeted] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Scroll to bottom on new messages
  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' });
  }, [messages, isTyping]);

  // Wave occasionally
  useEffect(() => {
    const id = setInterval(() => {
      setIsWaving(true);
      setTimeout(() => setIsWaving(false), 1200);
    }, 9000);
    return () => clearInterval(id);
  }, []);

  // Greeting when opened
  useEffect(() => {
    if (isOpen && !hasGreeted) {
      setHasGreeted(true);
      const greeting = destination
        ? `Hey! 👋 I'm ARIA, your AI travel concierge. I see you're planning a trip to **${destination}** — amazing choice! 🌴\n\nI can help you book flights, find hotels, recommend activities, answer visa questions, and much more. What would you like to know?`
        : `Hey there! 👋 I'm **ARIA** — your personal AI travel concierge!\n\nI'm here to help you plan the perfect trip. Ask me anything about flights, hotels, activities, budgets, visas, packing tips, or literally any travel question. 🌍\n\nWhere are you thinking of going?`;
      setTimeout(() => {
        setMessages([{ role: 'bot', text: greeting, ts: Date.now() }]);
      }, 400);
      inputRef.current?.focus();
    }
  }, [isOpen, hasGreeted, destination]);

  const sendMessage = useCallback(async (text: string) => {
    if (!text.trim() || loading) return;
    const userMsg: Message = { role: 'user', text: text.trim(), ts: Date.now() };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);
    setIsTyping(true);

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          persona: 'concierge',
          message: text,
          history: messages.map(m => ({
            role: m.role === 'user' ? 'user' : 'model',
            parts: [{ text: m.text }],
          })),
          context: {
            destination: destination || undefined,
            bookings: bookings.filter(b => b.status === 'Confirmed').slice(0, 5),
          },
        }),
      });
      if (!res.ok) throw new Error('API error');
      const data = await res.json();
      setMessages(prev => [...prev, { role: 'bot', text: data.response, ts: Date.now() }]);
    } catch {
      const fallback = getOfflineResponse(text);
      setMessages(prev => [...prev, { role: 'bot', text: fallback, ts: Date.now() }]);
    } finally {
      setLoading(false);
      setIsTyping(false);
    }
  }, [loading, messages, destination, bookings]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    sendMessage(input);
  };

  const renderText = (text: string) => {
    return text.split('\n').map((line, i) => {
      // Empty line
      if (line.trim() === '') return <div key={i} className="msg-spacer" />;

      // H3 header: ### Text
      if (line.startsWith('### ')) {
        return <div key={i} className="msg-h3">{renderInline(line.slice(4))}</div>;
      }
      // H2 header: ## Text
      if (line.startsWith('## ')) {
        return <div key={i} className="msg-h2">{renderInline(line.slice(3))}</div>;
      }
      // Bold-only line: **Text**
      if (/^\*\*[^*]+\*\*$/.test(line.trim())) {
        return <div key={i} className="msg-bold">{line.trim().slice(2, -2)}</div>;
      }
      // Bullet point: - text or * text
      if (/^[-*]\s/.test(line)) {
        return <div key={i} className="msg-bullet">• {renderInline(line.slice(2))}</div>;
      }
      // Numbered list: 1. text
      if (/^\d+\.\s/.test(line)) {
        const num = line.match(/^(\d+)\.\s/)?.[1];
        return <div key={i} className="msg-numbered"><span className="msg-num">{num}.</span>{renderInline(line.replace(/^\d+\.\s/, ''))}</div>;
      }
      // Normal line with inline formatting
      return <div key={i}>{renderInline(line)}</div>;
    });
  };

  const renderInline = (text: string): React.ReactNode[] => {
    // Split on **bold**, *italic*, and `code`
    const parts = text.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g);
    return parts.map((p, j) => {
      if (p.startsWith('**') && p.endsWith('**')) return <strong key={j}>{p.slice(2, -2)}</strong>;
      if (p.startsWith('*') && p.endsWith('*'))   return <em key={j}>{p.slice(1, -1)}</em>;
      if (p.startsWith('`') && p.endsWith('`'))   return <code key={j} className="msg-code">{p.slice(1, -1)}</code>;
      return <React.Fragment key={j}>{p}</React.Fragment>;
    });
  };

  return (
    <>
      {/* Floating Bot Character */}
      <div className="claude-bot-container">
        <div
          className={`claude-bot ${isWaving ? 'waving' : ''} ${isOpen ? 'bot-active' : ''}`}
          onClick={() => setIsOpen(o => !o)}
          title="Chat with ARIA"
        >
          <div className="bot-antenna"><div className="antenna-ball" /></div>
          <div className="bot-head">
            <div className="bot-ear left" />
            <div className="bot-ear right" />
            <div className="bot-face">
              <div className="bot-eyes">
                <div className="bot-eye"><div className="eye-pupil" /></div>
                <div className="bot-eye"><div className="eye-pupil" /></div>
              </div>
              <div className="bot-emblem">〜</div>
              <div className={`bot-mouth ${loading ? 'talking' : ''}`} />
            </div>
          </div>
          <div className="bot-body">
            <div className="body-screen">
              <div className="screen-dot" style={{ animationDelay: '0s' }} />
              <div className="screen-dot" style={{ animationDelay: '0.3s' }} />
              <div className="screen-dot" style={{ animationDelay: '0.6s' }} />
            </div>
            <div className="bot-arm left-arm" />
            <div className={`bot-arm right-arm ${isWaving ? 'wave-anim' : ''}`} />
            <div className="bot-legs">
              <div className="bot-leg" />
              <div className="bot-leg" />
            </div>
          </div>
          {messages.length > 0 && !isOpen && (
            <div className="bot-notif-dot" />
          )}
        </div>
        <div className="bot-label">ARIA ✦</div>
      </div>

      {/* Chat Panel */}
      {isOpen && (
        <div className="aria-panel">
          {/* Header */}
          <div className="aria-header">
            <div className="aria-header-info">
              <div className="aria-avatar">🤖</div>
              <div>
                <div className="aria-name">ARIA</div>
                <div className="aria-status">
                  {loading ? '⏳ Thinking…' : '🟢 AI Travel Concierge'}
                </div>
              </div>
            </div>
            <div className="aria-header-actions">
              <button className="aria-clear" onClick={() => { setMessages([]); setHasGreeted(false); }} title="Clear chat">🗑️</button>
              <button className="aria-close" onClick={() => setIsOpen(false)}>✕</button>
            </div>
          </div>

          {/* Messages */}
          <div className="aria-messages" ref={scrollRef}>
            {messages.map((m, i) => (
              <div key={i} className={`aria-msg ${m.role}`}>
                {m.role === 'bot' && <div className="aria-msg-avatar">🤖</div>}
                <div className="aria-msg-bubble">
                  {renderText(m.text)}
                </div>
              </div>
            ))}
            {isTyping && (
              <div className="aria-msg bot">
                <div className="aria-msg-avatar">🤖</div>
                <div className="aria-msg-bubble typing-indicator">
                  <span /><span /><span />
                </div>
              </div>
            )}
          </div>

          {/* Quick Prompts */}
          {messages.length <= 1 && (
            <div className="aria-quick-prompts">
              {QUICK_PROMPTS.map((q, i) => (
                <button key={i} className="quick-prompt-btn" onClick={() => sendMessage(q)}>
                  {q}
                </button>
              ))}
            </div>
          )}

          {/* Input */}
          <form className="aria-input-row" onSubmit={handleSubmit}>
            <input
              ref={inputRef}
              type="text"
              placeholder="Ask me anything about travel…"
              value={input}
              onChange={e => setInput(e.target.value)}
              disabled={loading}
            />
            <button type="submit" className="aria-send" disabled={loading || !input.trim()}>
              {loading ? '⏳' : '➤'}
            </button>
          </form>
        </div>
      )}
    </>
  );
};

export default ClaudeBot;
