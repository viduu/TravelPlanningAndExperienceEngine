import React, { useState } from 'react';
import { useBooking } from '../contexts/BookingContext';
import './BookingComponents.css';

interface Flight {
  id: string;
  airline: string;
  airline_code: string;
  flight_number: string;
  origin: string;
  destination: string;
  departure: string;
  arrival: string;
  duration: string;
  stops: number;
  stop_label: string;
  price: number;
  price_per_person: number;
  class: string;
  baggage_kg: number;
  seats_left: number;
  date: string;
  refundable: boolean;
  meal: boolean;
}

const AIRLINE_EMOJI: Record<string, string> = {
  EK: '🇦🇪', SQ: '🇸🇬', QR: '🇶🇦', LH: '🇩🇪', AF: '🇫🇷',
  BA: '🇬🇧', TK: '🇹🇷', AA: '🇺🇸', DL: '🇺🇸', UA: '🇺🇸',
};

const FlightSearch: React.FC = () => {
  const { destination, addBooking } = useBooking();
  const today = new Date().toISOString().split('T')[0];

  const [form, setForm] = useState({
    origin: '',
    destination: destination || '',
    date: today,
    passengers: 1,
  });
  const [flights, setFlights] = useState<Flight[]>([]);
  const [loading, setLoading] = useState(false);
  const [bookedId, setBookedId] = useState<string | null>(null);
  const [showModal, setShowModal] = useState<Flight | null>(null);
  const [traveler, setTraveler] = useState({ name: '', email: '' });

  const search = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.origin.trim() || !form.destination.trim()) return;
    setLoading(true);
    setFlights([]);
    try {
      const res = await fetch('/api/search-flights', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      });
      const data = await res.json();
      setFlights(data.flights || []);
    } catch {
      // Mock fallback if backend unavailable
      setFlights(mockFlights(form.origin, form.destination, form.date, form.passengers));
    } finally {
      setLoading(false);
    }
  };

  const book = () => {
    if (!showModal || !traveler.name || !traveler.email) return;
    const booking = addBooking({
      type: 'flight',
      item_id: showModal.id,
      item_data: showModal,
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
        <h2>✈️ Search Flights</h2>
        <p>Compare hundreds of flights and book instantly</p>
      </div>

      <form className="search-form glass-card" onSubmit={search}>
        <div className="search-row">
          <div className="search-field">
            <label>🛫 From</label>
            <input
              type="text" placeholder="City or airport (e.g. New York)"
              value={form.origin}
              onChange={e => setForm({ ...form, origin: e.target.value })}
              required
            />
          </div>
          <div className="swap-btn" onClick={() => setForm(f => ({ ...f, origin: f.destination, destination: f.origin }))}>
            ⇄
          </div>
          <div className="search-field">
            <label>🛬 To</label>
            <input
              type="text" placeholder="Destination"
              value={form.destination}
              onChange={e => setForm({ ...form, destination: e.target.value })}
              required
            />
          </div>
          <div className="search-field">
            <label>📅 Departure</label>
            <input type="date" value={form.date} min={today}
              onChange={e => setForm({ ...form, date: e.target.value })} />
          </div>
          <div className="search-field narrow">
            <label>👤 Passengers</label>
            <input type="number" min={1} max={9} value={form.passengers}
              onChange={e => setForm({ ...form, passengers: +e.target.value })} />
          </div>
          <button className="search-submit-btn" type="submit" disabled={loading}>
            {loading ? '🔍 Searching…' : '🔍 Search'}
          </button>
        </div>
      </form>

      {bookedId && (
        <div className="booking-success-toast">
          ✅ Flight booked successfully! Check My Bookings.
        </div>
      )}

      {flights.length > 0 && (
        <div className="results-section">
          <div className="results-header">
            <span className="results-count">{flights.length} flights found</span>
            <span className="results-sort">Sorted by price ↑</span>
          </div>
          <div className="flight-list">
            {flights.map(f => (
              <div key={f.id} className={`flight-card glass-card ${bookedId === f.id ? 'booked' : ''}`}>
                <div className="flight-airline">
                  <span className="airline-flag">{AIRLINE_EMOJI[f.airline_code] || '✈️'}</span>
                  <div>
                    <div className="airline-name">{f.airline}</div>
                    <div className="flight-number">{f.flight_number}</div>
                  </div>
                  <div className={`cabin-badge cabin-${f.class.replace(' ', '-').toLowerCase()}`}>{f.class}</div>
                </div>

                <div className="flight-route">
                  <div className="flight-point">
                    <div className="flight-time">{f.departure}</div>
                    <div className="flight-city">{f.origin}</div>
                  </div>
                  <div className="flight-middle">
                    <div className="flight-duration">{f.duration}</div>
                    <div className="flight-line">
                      <div className="line" />
                      <span className="stops-label">{f.stop_label}</span>
                    </div>
                  </div>
                  <div className="flight-point">
                    <div className="flight-time">{f.arrival}</div>
                    <div className="flight-city">{f.destination}</div>
                  </div>
                </div>

                <div className="flight-perks">
                  <span>🧳 {f.baggage_kg}kg</span>
                  {f.meal && <span>🍽️ Meal</span>}
                  {f.refundable && <span>↩️ Refundable</span>}
                  <span className={`seats-tag ${f.seats_left <= 3 ? 'urgent' : ''}`}>
                    {f.seats_left <= 3 ? `🔥 ${f.seats_left} left!` : `💺 ${f.seats_left} seats`}
                  </span>
                </div>

                <div className="flight-price-block">
                  <div className="price-amount">${f.price.toLocaleString()}</div>
                  {f.passengers > 1 && <div className="price-note">${f.price_per_person}/person</div>}
                  <button
                    className="book-btn"
                    onClick={() => setShowModal(f)}
                    disabled={bookedId === f.id}
                  >
                    {bookedId === f.id ? '✓ Booked' : 'Book Now'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {!loading && flights.length === 0 && (
        <div className="empty-search glass-card">
          <span>✈️</span>
          <p>Enter your origin and destination to find flights</p>
        </div>
      )}

      {/* Booking Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(null)}>
          <div className="modal-box glass-card" onClick={e => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setShowModal(null)}>✕</button>
            <h3>✈️ Complete Booking</h3>
            <div className="modal-summary">
              <strong>{showModal.airline}</strong> · {showModal.flight_number}<br />
              {showModal.origin} → {showModal.destination} · {showModal.departure} → {showModal.arrival}<br />
              <span className="modal-price">${showModal.price.toLocaleString()}</span>
            </div>
            <div className="modal-form">
              <label>Full Name</label>
              <input type="text" placeholder="As on passport"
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
              Confirm & Book for ${showModal.price.toLocaleString()}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

// Offline mock fallback
function mockFlights(origin: string, dest: string, date: string, pax: number): Flight[] {
  const airlines = [
    { airline: 'Emirates', airline_code: 'EK' },
    { airline: 'Singapore Airlines', airline_code: 'SQ' },
    { airline: 'Lufthansa', airline_code: 'LH' },
    { airline: 'British Airways', airline_code: 'BA' },
    { airline: 'Qatar Airways', airline_code: 'QR' },
  ];
  return airlines.map((a, i) => {
    const price = Math.round((400 + i * 120 + Math.random() * 100) * pax);
    const dep = `${(6 + i * 3) % 24}:${i % 2 === 0 ? '00' : '30'}`;
    const dur = `${8 + i}h ${i * 15}m`;
    return {
      id: `FL${10000 + i}`, ...a,
      flight_number: `${a.airline_code}${201 + i}`,
      origin: origin.slice(0, 3).toUpperCase(),
      destination: dest.slice(0, 3).toUpperCase(),
      departure: dep, arrival: '14:30', duration: dur,
      stops: i < 3 ? 0 : 1, stop_label: i < 3 ? 'Non-stop' : '1 Stop',
      price, price_per_person: Math.round(price / pax),
      class: ['Economy', 'Economy', 'Premium Economy', 'Business', 'Economy'][i],
      baggage_kg: [23, 23, 30, 40, 23][i],
      seats_left: Math.ceil(Math.random() * 12) + 1,
      date, refundable: i % 2 === 0, meal: i >= 3,
      passengers: pax,
    } as unknown as Flight;
  });
}

export default FlightSearch;
