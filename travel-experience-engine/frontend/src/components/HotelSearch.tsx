import React, { useState } from 'react';
import { useBooking } from '../contexts/BookingContext';
import './BookingComponents.css';

interface Hotel {
  id: string;
  name: string;
  stars: number;
  rating: number;
  rating_label: string;
  reviews: number;
  neighbourhood: string;
  price_per_night: number;
  total_price: number;
  nights: number;
  rooms: number;
  amenities: string[];
  check_in: string;
  check_out: string;
  cancellation: string;
  breakfast_included: boolean;
  room_types: string[];
}

const HotelSearch: React.FC = () => {
  const { destination, addBooking } = useBooking();
  const today = new Date().toISOString().split('T')[0];
  const tomorrow = new Date(Date.now() + 86400000).toISOString().split('T')[0];

  const [form, setForm] = useState({
    destination: destination || '',
    check_in: today,
    check_out: tomorrow,
    rooms: 1,
    guests: 2,
  });
  const [hotels, setHotels] = useState<Hotel[]>([]);
  const [loading, setLoading] = useState(false);
  const [bookedId, setBookedId] = useState<string | null>(null);
  const [showModal, setShowModal] = useState<Hotel | null>(null);
  const [traveler, setTraveler] = useState({ name: '', email: '' });
  const [expanded, setExpanded] = useState<string | null>(null);

  const search = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.destination.trim()) return;
    setLoading(true);
    setHotels([]);
    try {
      const res = await fetch('/api/search-hotels', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      });
      const data = await res.json();
      setHotels(data.hotels || []);
    } catch {
      setHotels(mockHotels(form.destination, form.check_in, form.check_out, form.rooms));
    } finally {
      setLoading(false);
    }
  };

  const book = () => {
    if (!showModal || !traveler.name || !traveler.email) return;
    addBooking({
      type: 'hotel',
      item_id: showModal.id,
      item_data: showModal,
      traveler_name: traveler.name,
      traveler_email: traveler.email,
      total_price: showModal.total_price,
    });
    setBookedId(showModal.id);
    setShowModal(null);
    setTimeout(() => setBookedId(null), 3000);
  };

  return (
    <div className="booking-page">
      <div className="booking-hero">
        <h2>🏨 Search Hotels</h2>
        <p>Find perfect stays from budget to luxury</p>
      </div>

      <form className="search-form glass-card" onSubmit={search}>
        <div className="search-row">
          <div className="search-field wide">
            <label>📍 Destination</label>
            <input
              type="text" placeholder="City or hotel name"
              value={form.destination}
              onChange={e => setForm({ ...form, destination: e.target.value })}
              required
            />
          </div>
          <div className="search-field">
            <label>📅 Check-in</label>
            <input type="date" value={form.check_in} min={today}
              onChange={e => setForm({ ...form, check_in: e.target.value })} />
          </div>
          <div className="search-field">
            <label>📅 Check-out</label>
            <input type="date" value={form.check_out} min={form.check_in}
              onChange={e => setForm({ ...form, check_out: e.target.value })} />
          </div>
          <div className="search-field narrow">
            <label>🛏️ Rooms</label>
            <input type="number" min={1} max={10} value={form.rooms}
              onChange={e => setForm({ ...form, rooms: +e.target.value })} />
          </div>
          <div className="search-field narrow">
            <label>👥 Guests</label>
            <input type="number" min={1} max={20} value={form.guests}
              onChange={e => setForm({ ...form, guests: +e.target.value })} />
          </div>
          <button className="search-submit-btn" type="submit" disabled={loading}>
            {loading ? '🔍 Searching…' : '🔍 Search'}
          </button>
        </div>
      </form>

      {bookedId && (
        <div className="booking-success-toast">
          ✅ Hotel reserved! Check My Bookings.
        </div>
      )}

      {hotels.length > 0 && (
        <div className="results-section">
          <div className="results-header">
            <span className="results-count">{hotels.length} properties found</span>
            <span className="results-sort">Best rated first ↓</span>
          </div>
          <div className="hotel-list">
            {hotels.map(h => (
              <div key={h.id} className={`hotel-card glass-card ${bookedId === h.id ? 'booked' : ''}`}>
                <div className="hotel-main">
                  <div className="hotel-info">
                    <div className="hotel-name-row">
                      <h3 className="hotel-name">{h.name}</h3>
                      <div className="stars">{'⭐'.repeat(h.stars)}</div>
                    </div>
                    <div className="hotel-location">📍 {h.neighbourhood}</div>
                    <div className="hotel-badges">
                      {h.breakfast_included && <span className="hbadge green">🍳 Breakfast included</span>}
                      <span className={`hbadge ${h.cancellation.includes('Free') ? 'green' : 'red'}`}>
                        {h.cancellation.includes('Free') ? '✅' : '⚠️'} {h.cancellation}
                      </span>
                    </div>
                    <div className="hotel-amenities">
                      {h.amenities.slice(0, 5).map((a, i) => (
                        <span key={i} className="amenity-tag">{a}</span>
                      ))}
                      {h.amenities.length > 5 && (
                        <span className="amenity-more" onClick={() => setExpanded(expanded === h.id ? null : h.id)}>
                          +{h.amenities.length - 5} more
                        </span>
                      )}
                    </div>
                    {expanded === h.id && (
                      <div className="hotel-amenities extra">
                        {h.amenities.slice(5).map((a, i) => (
                          <span key={i} className="amenity-tag">{a}</span>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="hotel-price-block">
                    <div className="hotel-rating-badge">
                      <span className="rating-score">{h.rating}</span>
                      <div>
                        <div className="rating-label">{h.rating_label}</div>
                        <div className="rating-reviews">{h.reviews.toLocaleString()} reviews</div>
                      </div>
                    </div>
                    <div className="per-night">${h.price_per_night}<span>/night</span></div>
                    <div className="total-stay">${h.total_price.toLocaleString()} total<br /><small>{h.nights} nights · {h.rooms} room{h.rooms > 1 ? 's' : ''}</small></div>
                    <button
                      className="book-btn"
                      onClick={() => setShowModal(h)}
                      disabled={bookedId === h.id}
                    >
                      {bookedId === h.id ? '✓ Reserved' : 'Reserve'}
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {!loading && hotels.length === 0 && (
        <div className="empty-search glass-card">
          <span>🏨</span>
          <p>Search a destination to find available hotels</p>
        </div>
      )}

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(null)}>
          <div className="modal-box glass-card" onClick={e => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setShowModal(null)}>✕</button>
            <h3>🏨 Confirm Reservation</h3>
            <div className="modal-summary">
              <strong>{showModal.name}</strong> {'⭐'.repeat(showModal.stars)}<br />
              Check-in: {showModal.check_in} · Check-out: {showModal.check_out}<br />
              {showModal.nights} nights · {showModal.rooms} room{showModal.rooms > 1 ? 's' : ''}<br />
              <span className="modal-price">${showModal.total_price.toLocaleString()}</span>
            </div>
            <div className="modal-form">
              <label>Full Name</label>
              <input type="text" placeholder="Guest name"
                value={traveler.name} onChange={e => setTraveler({ ...traveler, name: e.target.value })} />
              <label>Email</label>
              <input type="email" placeholder="booking@email.com"
                value={traveler.email} onChange={e => setTraveler({ ...traveler, email: e.target.value })} />
            </div>
            <button
              className="primary-btn"
              onClick={book}
              disabled={!traveler.name || !traveler.email}
            >
              Confirm Reservation · ${showModal.total_price.toLocaleString()}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

function mockHotels(dest: string, ci: string, co: string, rooms: number): Hotel[] {
  const names = ['Grand Marriott', 'Royal Hilton', 'Azure Hyatt', 'Imperial Sheraton', 'Luxe Four Seasons', 'Paradise Radisson'];
  const nights = Math.max(1, Math.ceil((new Date(co).getTime() - new Date(ci).getTime()) / 86400000));
  return names.map((name, i) => {
    const stars = [4, 5, 4, 5, 5, 3][i];
    const ppn = [180, 320, 200, 280, 450, 120][i];
    return {
      id: `HTL${10000 + i}`,
      name: `${name} ${dest}`,
      stars,
      rating: [8.9, 9.4, 8.5, 9.1, 9.7, 7.8][i],
      rating_label: ['Very Good', 'Exceptional', 'Superb', 'Exceptional', 'Exceptional', 'Good'][i],
      reviews: [1200, 800, 2100, 560, 340, 1800][i],
      neighbourhood: `City Centre, ${dest}`,
      price_per_night: ppn,
      total_price: ppn * nights * rooms,
      nights, rooms,
      amenities: ['🏊 Pool', '📶 Free WiFi', '🍳 Free Breakfast', '🧖 Spa', '💪 Gym'].slice(0, 3 + (i % 3)),
      check_in: ci, check_out: co,
      cancellation: ['Free cancellation', 'Free cancellation 48h before', 'Non-refundable'][i % 3],
      breakfast_included: i % 2 === 0,
      room_types: ['Standard Room', 'Deluxe Room'],
    };
  });
}

export default HotelSearch;
