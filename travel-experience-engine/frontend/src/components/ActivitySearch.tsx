import React, { useState, useEffect } from 'react';
import { useBooking } from '../contexts/BookingContext';
import './BookingComponents.css';

interface Activity {
  id: string;
  name: string;
  category: string;
  destination: string;
  duration: string;
  price: number;
  rating: number;
  reviews: number;
  max_group: number;
  includes: string[];
  difficulty: string;
  highlights: string[];
  cancellation: string;
  availability: string;
  languages: string[];
}

const CATEGORY_ICONS: Record<string, string> = {
  Beach: '🏖️', Mountain: '🏔️', City: '🏙️', Culture: '🎭',
  Adventure: '🪂', All: '🌍',
};

const DIFF_COLORS: Record<string, string> = {
  Easy: '#4ECDC4', Moderate: '#FFA500', Challenging: '#FF6B6B',
};

const ActivitySearch: React.FC = () => {
  const { destination, addBooking } = useBooking();
  const [dest, setDest] = useState(destination || '');
  const [activities, setActivities] = useState<Activity[]>([]);
  const [filtered, setFiltered] = useState<Activity[]>([]);
  const [loading, setLoading] = useState(false);
  const [categoryFilter, setCategoryFilter] = useState('All');
  const [bookedId, setBookedId] = useState<string | null>(null);
  const [showModal, setShowModal] = useState<Activity | null>(null);
  const [traveler, setTraveler] = useState({ name: '', email: '', date: '' });

  useEffect(() => {
    if (destination && !dest) setDest(destination);
  }, [destination]);

  useEffect(() => {
    if (categoryFilter === 'All') {
      setFiltered(activities);
    } else {
      setFiltered(activities.filter(a => a.category === categoryFilter));
    }
  }, [categoryFilter, activities]);

  const search = async (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!dest.trim()) return;
    setLoading(true);
    setActivities([]);
    setCategoryFilter('All');
    try {
      const res = await fetch('/api/search-activities', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ destination: dest }),
      });
      const data = await res.json();
      setActivities(data.activities || []);
    } catch {
      setActivities(mockActivities(dest));
    } finally {
      setLoading(false);
    }
  };

  const categories = ['All', ...Array.from(new Set(activities.map(a => a.category)))];

  const book = () => {
    if (!showModal || !traveler.name || !traveler.email || !traveler.date) return;
    addBooking({
      type: 'activity',
      item_id: showModal.id,
      item_data: { ...showModal, booked_date: traveler.date },
      traveler_name: traveler.name,
      traveler_email: traveler.email,
      total_price: showModal.price,
    });
    setBookedId(showModal.id);
    setShowModal(null);
    setTimeout(() => setBookedId(null), 3000);
  };

  return (
    <div className="booking-page">
      <div className="booking-hero">
        <h2>🎯 Discover Activities</h2>
        <p>Book tours, experiences, and adventures</p>
      </div>

      <form className="search-form glass-card" onSubmit={search}>
        <div className="search-row">
          <div className="search-field wide">
            <label>📍 Destination</label>
            <input
              type="text" placeholder="Where are you headed?"
              value={dest}
              onChange={e => setDest(e.target.value)}
              required
            />
          </div>
          <button className="search-submit-btn" type="submit" disabled={loading}>
            {loading ? '🔍 Loading…' : '🔍 Explore'}
          </button>
        </div>
      </form>

      {bookedId && (
        <div className="booking-success-toast">
          ✅ Activity booked! Check My Bookings.
        </div>
      )}

      {activities.length > 0 && (
        <>
          <div className="category-filters">
            {categories.map(cat => (
              <button
                key={cat}
                className={`cat-filter-btn ${categoryFilter === cat ? 'active' : ''}`}
                onClick={() => setCategoryFilter(cat)}
              >
                {CATEGORY_ICONS[cat] || '🎯'} {cat}
              </button>
            ))}
          </div>

          <div className="activity-grid">
            {filtered.map(a => (
              <div key={a.id} className={`activity-card glass-card ${bookedId === a.id ? 'booked' : ''}`}>
                <div className="activity-category-bar" style={{ background: `${DIFF_COLORS[a.difficulty]}33` }}>
                  <span>{CATEGORY_ICONS[a.category] || '🎯'} {a.category}</span>
                  <span className="difficulty-tag" style={{ color: DIFF_COLORS[a.difficulty] }}>
                    {a.difficulty}
                  </span>
                </div>

                <h3 className="activity-name">{a.name}</h3>
                <div className="activity-meta">
                  <span>⏱️ {a.duration}</span>
                  <span>👥 Max {a.max_group}</span>
                  <span>🗣️ {a.languages[0]}</span>
                </div>

                <div className="activity-rating">
                  {'⭐'.repeat(Math.round(a.rating))} <strong>{a.rating}</strong>
                  <span className="rev-count">({a.reviews} reviews)</span>
                </div>

                <ul className="activity-highlights">
                  {a.highlights.map((h, i) => <li key={i}>{h}</li>)}
                </ul>

                <div className="activity-includes">
                  {a.includes.map((inc, i) => (
                    <span key={i} className="include-tag">✓ {inc}</span>
                  ))}
                </div>

                <div className="activity-cancel">{a.cancellation}</div>

                <div className="activity-footer">
                  <div className="activity-price">
                    <span className="price-from">From</span>
                    <span className="price-val">${a.price}</span>
                    <span className="price-pp">/ person</span>
                  </div>
                  <button
                    className="book-btn"
                    onClick={() => setShowModal(a)}
                    disabled={bookedId === a.id}
                  >
                    {bookedId === a.id ? '✓ Booked' : 'Book Activity'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </>
      )}

      {!loading && activities.length === 0 && (
        <div className="empty-search glass-card">
          <span>🎯</span>
          <p>Enter a destination to discover amazing activities and experiences</p>
        </div>
      )}

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(null)}>
          <div className="modal-box glass-card" onClick={e => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setShowModal(null)}>✕</button>
            <h3>{showModal.name}</h3>
            <div className="modal-summary">
              ⏱️ {showModal.duration} · 👥 Max {showModal.max_group} · {showModal.difficulty}<br />
              📍 {showModal.destination}<br />
              <span className="modal-price">${showModal.price} per person</span>
            </div>
            <div className="modal-form">
              <label>Full Name</label>
              <input type="text" placeholder="Your name"
                value={traveler.name} onChange={e => setTraveler({ ...traveler, name: e.target.value })} />
              <label>Email</label>
              <input type="email" placeholder="booking@email.com"
                value={traveler.email} onChange={e => setTraveler({ ...traveler, email: e.target.value })} />
              <label>Preferred Date</label>
              <input type="date" value={traveler.date}
                onChange={e => setTraveler({ ...traveler, date: e.target.value })} />
            </div>
            <button
              className="primary-btn"
              onClick={book}
              disabled={!traveler.name || !traveler.email || !traveler.date}
            >
              Book for ${showModal.price}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

function mockActivities(dest: string): Activity[] {
  return [
    { id: 'ACT10001', name: '🏛️ Skip-the-Line Museum Pass', category: 'City', destination: dest, duration: '3h', price: 38, rating: 4.7, reviews: 892, max_group: 15, includes: ['Expert Guide', 'Entrance Fees', 'Photos'], difficulty: 'Easy', highlights: [`Discover the best of ${dest}`, 'Skip long queues', 'Expert commentary'], cancellation: 'Free cancellation up to 24h', availability: 'Daily', languages: ['English', 'Spanish'] },
    { id: 'ACT10002', name: '🍜 Street Food Walking Tour', category: 'Culture', destination: dest, duration: '2h', price: 45, rating: 4.9, reviews: 1240, max_group: 12, includes: ['Guide', 'Food Tastings', 'Refreshments'], difficulty: 'Easy', highlights: ['Try 8+ local dishes', `Hidden gems of ${dest}`, 'Local market visits'], cancellation: 'Free cancellation up to 24h', availability: 'Daily', languages: ['English', 'French'] },
    { id: 'ACT10003', name: '🚴 E-Bike City Exploration', category: 'City', destination: dest, duration: '3h', price: 50, rating: 4.8, reviews: 560, max_group: 10, includes: ['E-Bike', 'Helmet', 'Guide', 'Insurance'], difficulty: 'Easy', highlights: ['Cover more ground', 'Scenic routes', 'Instagram spots'], cancellation: 'Free cancellation up to 24h', availability: 'Mon-Sat', languages: ['English'] },
    { id: 'ACT10004', name: '🪂 Skydiving Experience', category: 'Adventure', destination: dest, duration: 'Half Day', price: 280, rating: 4.9, reviews: 320, max_group: 8, includes: ['Instructor', 'Equipment', 'Photos', 'Certificate', 'Insurance'], difficulty: 'Challenging', highlights: ['12,000ft tandem jump', `Panoramic views of ${dest}`, 'Professional photos'], cancellation: 'Free cancellation up to 48h', availability: 'Weekends', languages: ['English'] },
    { id: 'ACT10005', name: '🎭 Evening Cultural Show', category: 'Culture', destination: dest, duration: '3h', price: 85, rating: 4.6, reviews: 780, max_group: 20, includes: ['Ticket', 'Dinner', 'Transport'], difficulty: 'Easy', highlights: ['Authentic performances', 'Traditional cuisine', 'VIP seating'], cancellation: 'Free cancellation up to 24h', availability: 'Daily except Tuesday', languages: ['English', 'German'] },
    { id: 'ACT10006', name: '📸 Sunrise Photography Tour', category: 'City', destination: dest, duration: '2h', price: 40, rating: 4.8, reviews: 430, max_group: 8, includes: ['Guide', 'Hotspot Access'], difficulty: 'Easy', highlights: ['Golden hour shots', 'Pro photography tips', 'Hidden viewpoints'], cancellation: 'Free cancellation up to 24h', availability: 'Daily', languages: ['English'] },
  ];
}

export default ActivitySearch;
