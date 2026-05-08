import React, { useState } from 'react';
import { useBooking, BookingItem } from '../contexts/BookingContext';
import './BookingComponents.css';

const TYPE_ICON: Record<string, string> = {
  flight: '✈️', hotel: '🏨', activity: '🎯',
};

const TYPE_COLOR: Record<string, string> = {
  flight: '#4ECDC4', hotel: '#FFA500', activity: '#FF6B6B',
};

function FlightSummary({ d }: { d: Record<string, any> }) {
  return (
    <div className="booking-detail">
      <span>{d.airline} · {d.flight_number}</span>
      <span>{d.origin} → {d.destination}</span>
      <span>{d.departure} → {d.arrival} · {d.duration}</span>
      <span className="detail-tag">{d.class} · {d.stop_label}</span>
      <span>{d.date}</span>
    </div>
  );
}

function HotelSummary({ d }: { d: Record<string, any> }) {
  return (
    <div className="booking-detail">
      <span>{'⭐'.repeat(d.stars)} {d.name}</span>
      <span>📍 {d.neighbourhood}</span>
      <span>{d.check_in} → {d.check_out} · {d.nights} nights</span>
      <span className="detail-tag">{d.rooms} room{d.rooms > 1 ? 's' : ''}</span>
    </div>
  );
}

function ActivitySummary({ d }: { d: Record<string, any> }) {
  return (
    <div className="booking-detail">
      <span>{d.name}</span>
      <span>📍 {d.destination}</span>
      <span>⏱️ {d.duration} · {d.difficulty}</span>
      {d.booked_date && <span className="detail-tag">📅 {d.booked_date}</span>}
    </div>
  );
}

const BookingsPanel: React.FC = () => {
  const { bookings, cancelBooking, totalSpent } = useBooking();
  const [filter, setFilter] = useState<'all' | 'flight' | 'hotel' | 'activity'>('all');
  const [cancelConfirm, setCancelConfirm] = useState<string | null>(null);

  const visible = filter === 'all' ? bookings : bookings.filter(b => b.type === filter);
  const confirmed = bookings.filter(b => b.status === 'Confirmed');
  const counts = {
    flight: bookings.filter(b => b.type === 'flight' && b.status === 'Confirmed').length,
    hotel: bookings.filter(b => b.type === 'hotel' && b.status === 'Confirmed').length,
    activity: bookings.filter(b => b.type === 'activity' && b.status === 'Confirmed').length,
  };

  return (
    <div className="booking-page">
      <div className="booking-hero">
        <h2>📋 My Bookings</h2>
        <p>Your complete travel portfolio</p>
      </div>

      {/* Summary Cards */}
      <div className="bookings-summary">
        <div className="summary-card glass-card">
          <div className="summary-icon">✈️</div>
          <div className="summary-info">
            <div className="summary-count">{counts.flight}</div>
            <div className="summary-label">Flights</div>
          </div>
        </div>
        <div className="summary-card glass-card">
          <div className="summary-icon">🏨</div>
          <div className="summary-info">
            <div className="summary-count">{counts.hotel}</div>
            <div className="summary-label">Hotels</div>
          </div>
        </div>
        <div className="summary-card glass-card">
          <div className="summary-icon">🎯</div>
          <div className="summary-info">
            <div className="summary-count">{counts.activity}</div>
            <div className="summary-label">Activities</div>
          </div>
        </div>
        <div className="summary-card glass-card highlight-card">
          <div className="summary-icon">💳</div>
          <div className="summary-info">
            <div className="summary-count">${totalSpent.toLocaleString()}</div>
            <div className="summary-label">Total Spent</div>
          </div>
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="bookings-filters">
        {(['all', 'flight', 'hotel', 'activity'] as const).map(f => (
          <button
            key={f}
            className={`filter-tab ${filter === f ? 'active' : ''}`}
            onClick={() => setFilter(f)}
          >
            {f === 'all' ? '🗂️ All' : `${TYPE_ICON[f]} ${f.charAt(0).toUpperCase() + f.slice(1)}s`}
          </button>
        ))}
      </div>

      {visible.length === 0 ? (
        <div className="empty-bookings glass-card">
          <div className="empty-icons">
            <span className="float-icon">✈️</span>
            <span className="float-icon" style={{ animationDelay: '0.4s' }}>🏨</span>
            <span className="float-icon" style={{ animationDelay: '0.8s' }}>🎯</span>
          </div>
          <h3>No bookings yet</h3>
          <p>Search for flights, hotels, and activities to start building your trip!</p>
        </div>
      ) : (
        <div className="bookings-list">
          {visible.map(b => (
            <div key={b.booking_id} className={`booking-item glass-card ${b.status === 'Cancelled' ? 'cancelled' : ''}`}>
              <div className="booking-type-bar" style={{ background: `${TYPE_COLOR[b.type]}33`, borderColor: `${TYPE_COLOR[b.type]}66` }}>
                <div className="booking-type-label">
                  <span style={{ color: TYPE_COLOR[b.type] }}>{TYPE_ICON[b.type]}</span>
                  <span style={{ color: TYPE_COLOR[b.type] }}>{b.type.toUpperCase()}</span>
                  <span className={`status-chip ${b.status === 'Confirmed' ? 'confirmed' : 'cancelled'}`}>
                    {b.status === 'Confirmed' ? '✅ Confirmed' : '❌ Cancelled'}
                  </span>
                </div>
                <div className="booking-id-label">#{b.booking_id}</div>
              </div>

              <div className="booking-body">
                {b.type === 'flight' && <FlightSummary d={b.item_data} />}
                {b.type === 'hotel' && <HotelSummary d={b.item_data} />}
                {b.type === 'activity' && <ActivitySummary d={b.item_data} />}

                <div className="booking-footer">
                  <div className="booking-traveler">
                    👤 {b.traveler_name} · {b.traveler_email}
                  </div>
                  <div className="booking-price-actions">
                    <span className="booking-total">${b.total_price.toLocaleString()}</span>
                    {b.status === 'Confirmed' && (
                      cancelConfirm === b.booking_id ? (
                        <div className="cancel-confirm-row">
                          <span>Cancel this booking?</span>
                          <button className="confirm-cancel-btn" onClick={() => { cancelBooking(b.booking_id); setCancelConfirm(null); }}>
                            Yes, cancel
                          </button>
                          <button className="keep-btn" onClick={() => setCancelConfirm(null)}>Keep</button>
                        </div>
                      ) : (
                        <button className="cancel-btn" onClick={() => setCancelConfirm(b.booking_id)}>
                          Cancel
                        </button>
                      )
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default BookingsPanel;
