import { useState, useRef, useCallback } from 'react'
import PreferenceForm from './components/PreferenceForm'
import ItineraryDisplay from './components/ItineraryDisplay'
import MapView from './components/MapView'
import ChatPanel from './components/ChatPanel'
import ClaudeBot from './components/ClaudeBot'
import FlightSearch from './components/FlightSearch'
import HotelSearch from './components/HotelSearch'
import ActivitySearch from './components/ActivitySearch'
import BookingsPanel from './components/BookingsPanel'
import { BookingProvider, useBooking } from './contexts/BookingContext'
import { useAmbientMusic } from './hooks/useAmbientMusic'
import './App.css'

const DEFAULT_BG = 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?q=80&w=2000&auto=format&fit=crop';

const DESTINATION_FALLBACKS: Record<string, string> = {
  'bali': 'https://images.unsplash.com/photo-1537996194471-e657df975ab4?q=80&w=2000&auto=format&fit=crop',
  'paris': 'https://images.unsplash.com/photo-1502602898657-3e91760cbb34?q=80&w=2000&auto=format&fit=crop',
  'santorini': 'https://images.unsplash.com/photo-1570077188670-e3a8d69ac5ff?q=80&w=2000&auto=format&fit=crop',
  'maldives': 'https://images.unsplash.com/photo-1514282401047-d79a71a590e8?q=80&w=2000&auto=format&fit=crop',
  'tokyo': 'https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?q=80&w=2000&auto=format&fit=crop',
  'new york': 'https://images.unsplash.com/photo-1485871981521-5b1fd3805eee?q=80&w=2000&auto=format&fit=crop',
  'rome': 'https://images.unsplash.com/photo-1552832230-c0197dd311b5?q=80&w=2000&auto=format&fit=crop',
  'dubai': 'https://images.unsplash.com/photo-1512453979798-5ea266f8880c?q=80&w=2000&auto=format&fit=crop',
  'sydney': 'https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?q=80&w=2000&auto=format&fit=crop',
  'hawaii': 'https://images.unsplash.com/photo-1559494007-9f5847c49d94?q=80&w=2000&auto=format&fit=crop',
  'barcelona': 'https://images.unsplash.com/photo-1539037116277-4db20889f2d4?q=80&w=2000&auto=format&fit=crop',
  'amsterdam': 'https://images.unsplash.com/photo-1512470876302-972faa2aa9a4?q=80&w=2000&auto=format&fit=crop',
  'london': 'https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?q=80&w=2000&auto=format&fit=crop',
  'bangkok': 'https://images.unsplash.com/photo-1508009603885-50cf7c579365?q=80&w=2000&auto=format&fit=crop',
  'phuket': 'https://images.unsplash.com/photo-1589394815804-964ed0be2eb5?q=80&w=2000&auto=format&fit=crop',
  'iceland': 'https://images.unsplash.com/photo-1520769629538-b5cf30c75494?q=80&w=2000&auto=format&fit=crop',
  'greece': 'https://images.unsplash.com/photo-1533105079780-92b9be482077?q=80&w=2000&auto=format&fit=crop',
  'morocco': 'https://images.unsplash.com/photo-1539020140153-e479b8c22e70?q=80&w=2000&auto=format&fit=crop',
  'india': 'https://images.unsplash.com/photo-1524492412937-b28074a5d7da?q=80&w=2000&auto=format&fit=crop',
  'switzerland': 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?q=80&w=2000&auto=format&fit=crop',
  'peru': 'https://images.unsplash.com/photo-1526392060635-9d6019884377?q=80&w=2000&auto=format&fit=crop',
  'mexico': 'https://images.unsplash.com/photo-1518638150340-f706e86654de?q=80&w=2000&auto=format&fit=crop',
  'kenya': 'https://images.unsplash.com/photo-1547471080-7cc2caa01a7e?q=80&w=2000&auto=format&fit=crop',
};

async function fetchDestinationImage(destination: string): Promise<string> {
  const key = destination.toLowerCase().trim();
  const accessKey = import.meta.env.VITE_UNSPLASH_ACCESS_KEY;
  if (accessKey) {
    try {
      const res = await fetch(
        `https://api.unsplash.com/search/photos?query=${encodeURIComponent(destination)}&orientation=landscape&per_page=1`,
        { headers: { Authorization: `Client-ID ${accessKey}` } }
      );
      if (res.ok) {
        const data = await res.json();
        if (data.results?.length > 0) return data.results[0].urls.regular + '&w=2000';
      }
    } catch { /* fall through */ }
  }
  const pexelsKey = import.meta.env.VITE_PEXELS_API_KEY;
  if (pexelsKey) {
    try {
      const res = await fetch(
        `https://api.pexels.com/v1/search?query=${encodeURIComponent(destination)}&orientation=landscape&per_page=1`,
        { headers: { Authorization: pexelsKey } }
      );
      if (res.ok) {
        const data = await res.json();
        if (data.photos?.length > 0) return data.photos[0].src.large2x;
      }
    } catch { /* fall through */ }
  }
  const match = Object.keys(DESTINATION_FALLBACKS).find(k => key.includes(k) || k.includes(key));
  return match ? DESTINATION_FALLBACKS[match] : DEFAULT_BG;
}

type Tab = 'plan' | 'flights' | 'hotels' | 'activities' | 'bookings';

const TABS: { id: Tab; label: string; icon: string }[] = [
  { id: 'plan', label: 'Plan Trip', icon: '🗺️' },
  { id: 'flights', label: 'Flights', icon: '✈️' },
  { id: 'hotels', label: 'Hotels', icon: '🏨' },
  { id: 'activities', label: 'Activities', icon: '🎯' },
  { id: 'bookings', label: 'My Bookings', icon: '📋' },
];

function AppInner() {
  const [activeTab, setActiveTab] = useState<Tab>('plan')
  const [itinerary, setItinerary] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [refining, setRefining] = useState(false)
  const [updateMessage, setUpdateMessage] = useState<string | null>(null)
  const [layers, setLayers] = useState<[string, string]>([DEFAULT_BG, DEFAULT_BG])
  const [activeLayer, setActiveLayer] = useState<0 | 1>(0)
  const { playing: musicPlaying, toggle: toggleMusic } = useAmbientMusic()
  const { setDestination, bookings } = useBooking()

  const debounceRef = useRef<NodeJS.Timeout | null>(null)
  const imageCache = useRef<Map<string, string>>(new Map())

  const transitionBackground = useCallback((url: string) => {
    const next = (1 - activeLayer) as 0 | 1;
    setLayers(prev => { const u = [...prev] as [string, string]; u[next] = url; return u; });
    setActiveLayer(next);
  }, [activeLayer]);

  const updateBackground = useCallback(async (dest: string) => {
    const trimmed = dest.trim();
    if (!trimmed) return;
    const cacheKey = trimmed.toLowerCase();
    if (imageCache.current.has(cacheKey)) { transitionBackground(imageCache.current.get(cacheKey)!); return; }
    const url = await fetchDestinationImage(trimmed);
    imageCache.current.set(cacheKey, url);
    transitionBackground(url);
  }, [transitionBackground]);

  const handleDestinationChange = useCallback((dest: string) => {
    if (debounceRef.current) clearTimeout(debounceRef.current);
    if (!dest.trim()) return;
    setDestination(dest);
    debounceRef.current = setTimeout(() => updateBackground(dest), 500);
  }, [updateBackground, setDestination]);

  const handleGenerate = async (data: any) => {
    setLoading(true);
    setDestination(data.destination);
    await updateBackground(data.destination);
    try {
      const res = await fetch('/api/generate-itinerary', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      const result = await res.json();
      setItinerary(result);
    } catch (err) {
      console.error(err);
      alert('Error generating itinerary. Check if backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const handleRefine = async () => {
    if (!itinerary) return;
    setRefining(true);
    try {
      const simRes = await fetch('/api/simulate-update', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(itinerary),
      });
      const { context } = await simRes.json();
      setUpdateMessage(context);
      const refineRes = await fetch('/api/refine-itinerary', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ current_itinerary: itinerary, update_context: context }),
      });
      setItinerary(await refineRes.json());
    } catch (err) { console.error(err); }
    finally {
      setRefining(false);
      setTimeout(() => setUpdateMessage(null), 5000);
    }
  };

  const confirmedCount = bookings.filter(b => b.status === 'Confirmed').length;

  return (
    <div className="app-container">
      {layers.map((url, i) => (
        <div key={i} className="bg-layer" style={{ backgroundImage: `url(${url})`, opacity: i === activeLayer ? 1 : 0 }} />
      ))}
      <div className="bg-gradient-overlay" />

      {/* Header */}
      <header className="app-header glass-card">
        <div className="logo">
          <span className="logo-icon">✈️</span>
          <h1>Vacation Engine</h1>
        </div>
        <div className="header-right">
          <div className="header-tagline">🌴 Full-Service Travel Agency 🏖️</div>
          <button className={`music-btn ${musicPlaying ? 'music-on' : ''}`} onClick={toggleMusic} title={musicPlaying ? 'Pause music' : 'Play music'}>
            {musicPlaying ? '🔊' : '🔇'}<span>{musicPlaying ? 'Music On' : 'Music Off'}</span>
          </button>
        </div>
      </header>

      {updateMessage && (
        <div className="notification-bar"><span>✨</span>{updateMessage}</div>
      )}

      {/* Tab Navigation */}
      <nav className="tab-nav glass-card">
        {TABS.map(tab => (
          <button
            key={tab.id}
            className={`tab-btn ${activeTab === tab.id ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.id)}
          >
            <span className="tab-icon">{tab.icon}</span>
            <span className="tab-label">{tab.label}</span>
            {tab.id === 'bookings' && confirmedCount > 0 && (
              <span className="tab-badge">{confirmedCount}</span>
            )}
          </button>
        ))}
      </nav>

      <main className="dashboard">
        {/* PLAN TRIP */}
        {activeTab === 'plan' && (
          <>
            <section className="hero-welcome stagger-entry">
              <div className="hero-badge">🗺️ AI-Powered Travel Planning</div>
              <h1 className="hero-title">Your Dream Escape</h1>
              <p className="hero-sub">Instantly design a personalized itinerary powered by AI.</p>
            </section>
            <section className="controls stagger-entry">
              <PreferenceForm onSubmit={handleGenerate} onDestinationChange={handleDestinationChange} loading={loading} />
            </section>
            <section className="content stagger-entry">
              {itinerary ? (
                <div className="result-grid">
                  <ItineraryDisplay itinerary={itinerary} onRefine={handleRefine} refining={refining} />
                  <MapView itinerary={itinerary} />
                </div>
              ) : (
                <div className="empty-state glass-card">
                  <div className="empty-icons">
                    <span className="float-icon" style={{ animationDelay: '0s' }}>🌴</span>
                    <span className="float-icon" style={{ animationDelay: '0.4s' }}>✈️</span>
                    <span className="float-icon" style={{ animationDelay: '0.8s' }}>🏖️</span>
                  </div>
                  <h3>Start Your Adventure</h3>
                  <p>Fill in the form above to generate your AI-powered itinerary — then use the tabs to book flights, hotels, and activities!</p>
                </div>
              )}
            </section>
          </>
        )}

        {activeTab === 'flights' && <FlightSearch />}
        {activeTab === 'hotels' && <HotelSearch />}
        {activeTab === 'activities' && <ActivitySearch />}
        {activeTab === 'bookings' && <BookingsPanel />}
      </main>

      <ClaudeBot />
      <ChatPanel />
    </div>
  );
}

function App() {
  return (
    <BookingProvider>
      <AppInner />
    </BookingProvider>
  );
}

export default App
