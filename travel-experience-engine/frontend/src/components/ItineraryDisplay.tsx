import React, { useState, useEffect } from 'react';
import { useBooking } from '../contexts/BookingContext';

interface Activity {
  time: string;
  description: string;
  location: string;
  maps_url?: string;
  estimated_cost: number;
  transit_to_next?: string;
  duration?: string;
}

interface DayPlan {
  day: number;
  theme?: string;
  activities: Activity[];
}

interface BudgetCategory {
  category: string;
  description: string;
  local_cost: number;
  usd_cost: number;
}

interface LivePackage {
  id: string;
  name: string;
  category: string;
  district: string;
  venue: string;
  description: string;
  price: number;
  duration: string;
  rating: number;
  reviews: number;
  includes: string[];
  availability: string;
  badge: string;
}

interface ItineraryDisplayProps {
  itinerary: {
    destination: string;
    reasoning: {
      constraint_analysis: string;
      preference_scoring: string;
      optimization: string;
    };
    days: DayPlan[];
    packages: any[];
    budget_breakdown: BudgetCategory[];
    total_cost_usd: number;
  };
  onRefine: () => void;
  refining: boolean;
}

const BADGE_COLORS: Record<string, string> = {
  'Best Seller':   '#FF6B6B',
  'Top Rated':     '#FFA500',
  'Exclusive':     '#9B59B6',
  'Must Do':       '#E74C3C',
  'Sell-Out':      '#E67E22',
  'Bucket List':   '#1ABC9C',
  'Rare Access':   '#8E44AD',
  'Rare':          '#8E44AD',
  'Ultra Exclusive': '#C0392B',
  'Cultural Icon': '#2980B9',
  'Iconic':        '#16A085',
  'Wow Factor':    '#D35400',
  'Popular':       '#27AE60',
};

const CATEGORY_ICONS: Record<string, string> = {
  'Shows & Events': '🎭',
  'Tours':          '🗺️',
  'Adventures':     '🏔️',
  'Experiences':    '✨',
  'Dining':         '🍽️',
};

function StarRating({ rating }: { rating: number }) {
  const full = Math.floor(rating);
  const half = rating - full >= 0.5;
  return (
    <span className="pkg-stars" title={`${rating} / 5`}>
      {'★'.repeat(full)}{half ? '½' : ''}{'☆'.repeat(5 - full - (half ? 1 : 0))}
    </span>
  );
}

interface BookModalProps {
  pkg: LivePackage;
  onClose: () => void;
  onConfirm: (name: string, email: string) => void;
}

function BookModal({ pkg, onClose, onConfirm }: BookModalProps) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim() || !email.trim()) return;
    setSubmitted(true);
    onConfirm(name, email);
  };

  return (
    <div className="booking-modal-overlay" onClick={onClose}>
      <div className="booking-modal" onClick={e => e.stopPropagation()}>
        {submitted ? (
          <div className="booking-success">
            <div className="success-icon">🎉</div>
            <h3>Booking Confirmed!</h3>
            <p><strong>{pkg.name}</strong></p>
            <p>Confirmation sent to <strong>{email}</strong></p>
            <p className="success-price">Total: <strong>${pkg.price}</strong></p>
            <button className="modal-btn primary-btn" onClick={onClose}>Done</button>
          </div>
        ) : (
          <>
            <div className="modal-header">
              <h3>Reserve Experience</h3>
              <button className="modal-close" onClick={onClose}>✕</button>
            </div>
            <div className="modal-pkg-summary">
              <div className="modal-pkg-name">{pkg.name}</div>
              <div className="modal-pkg-meta">
                <span>📍 {pkg.venue}</span>
                <span>⏱️ {pkg.duration}</span>
                <span className="modal-pkg-price">${pkg.price} <small>per person</small></span>
              </div>
              <div className="modal-includes">
                <strong>Includes:</strong> {pkg.includes.join(' · ')}
              </div>
            </div>
            <form onSubmit={handleSubmit} className="booking-form">
              <label>Full Name</label>
              <input
                type="text"
                placeholder="Your name"
                value={name}
                onChange={e => setName(e.target.value)}
                required
              />
              <label>Email</label>
              <input
                type="email"
                placeholder="your@email.com"
                value={email}
                onChange={e => setEmail(e.target.value)}
                required
              />
              <div className="modal-availability">
                🗓️ {pkg.availability}
              </div>
              <button type="submit" className="modal-btn primary-btn" disabled={!name.trim() || !email.trim()}>
                Confirm & Reserve — ${pkg.price}
              </button>
            </form>
          </>
        )}
      </div>
    </div>
  );
}

const ItineraryDisplay: React.FC<ItineraryDisplayProps> = ({ itinerary, onRefine, refining }) => {
  const { addBooking } = useBooking();
  const [livePackages, setLivePackages] = useState<LivePackage[]>([]);
  const [pkgLoading, setPkgLoading] = useState(false);
  const [selectedPkg, setSelectedPkg] = useState<LivePackage | null>(null);
  const [bookedIds, setBookedIds] = useState<Set<string>>(new Set());

  useEffect(() => {
    if (!itinerary.destination) return;
    setPkgLoading(true);
    fetch('/api/search-packages', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ destination: itinerary.destination }),
    })
      .then(r => r.json())
      .then(data => setLivePackages(data.packages || []))
      .catch(() => setLivePackages([]))
      .finally(() => setPkgLoading(false));
  }, [itinerary.destination]);

  const handleConfirmBooking = (pkg: LivePackage, name: string, email: string) => {
    addBooking({
      type: 'activity',
      item_id: pkg.id,
      item_data: {
        name: pkg.name,
        venue: pkg.venue,
        district: pkg.district,
        category: pkg.category,
        duration: pkg.duration,
        availability: pkg.availability,
        includes: pkg.includes,
        destination: itinerary.destination,
      },
      traveler_name: name,
      traveler_email: email,
      total_price: pkg.price,
    });
    setBookedIds(prev => new Set([...prev, pkg.id]));
  };

  return (
    <div className="itinerary-display animate-fade-in">
      <div className="itinerary-header">
        <div className="header-titles">
          <span className="badge">Elite AI Generated</span>
          <h2>Expedition: {itinerary.destination}</h2>
        </div>
        <button className="refine-btn primary-btn" onClick={onRefine} disabled={refining}>
          {refining ? '⚡ Analyzing Real-time Data...' : '🔄 Simulate Real-time Update'}
        </button>
      </div>

      {/* Reasoning Section */}
      <div className="reasoning-grid">
        <div className="reasoning-card glass">
          <h4>🧠 Constraint Analysis</h4>
          <p>{itinerary.reasoning.constraint_analysis}</p>
        </div>
        <div className="reasoning-card glass">
          <h4>🎯 Preference Scoring</h4>
          <p>{itinerary.reasoning.preference_scoring}</p>
        </div>
        <div className="reasoning-card glass">
          <h4>🚀 Optimization Pass</h4>
          <p>{itinerary.reasoning.optimization}</p>
        </div>
      </div>

      {/* Day-by-Day Itinerary */}
      <div className="days-container">
        {itinerary.days.map((day) => (
          <div key={day.day} className="day-card glass">
            <div className="day-header">
              <div className="day-header-left">
                <h3>Day {day.day}</h3>
                {day.theme && <span className="day-theme">{day.theme}</span>}
              </div>
              <span className="day-activity-count">{day.activities.length} stops</span>
            </div>
            <div className="activities">
              {day.activities.map((activity, idx) => (
                <div key={idx} className="activity-item">
                  <div className="time-line">
                    <span className="time">{activity.time}</span>
                    <div className="dot"></div>
                    {idx < day.activities.length - 1 && <div className="time-connector" />}
                  </div>
                  <div className="activity-details">
                    <div className="activity-title">
                      <strong>{activity.location}</strong>
                      {activity.maps_url && (
                        <a href={activity.maps_url} target="_blank" rel="noreferrer" className="maps-link">
                          📍 Maps
                        </a>
                      )}
                    </div>
                    <p>{activity.description}</p>
                    <div className="activity-meta-row">
                      {activity.duration && (
                        <span className="activity-duration">⏱ {activity.duration}</span>
                      )}
                      {activity.estimated_cost > 0 && (
                        <span className="cost-tag">${activity.estimated_cost}</span>
                      )}
                      {activity.estimated_cost === 0 && (
                        <span className="cost-tag free">Free</span>
                      )}
                    </div>
                    {activity.transit_to_next && idx < day.activities.length - 1 && (
                      <div className="transit-strip">{activity.transit_to_next}</div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Live Packages Section */}
      <div className="packages-section">
        <div className="packages-heading">
          <h3>🎟️ Exclusive Experiences in {itinerary.destination}</h3>
          <p className="packages-sub">Curated shows, tours & adventures — reserve instantly</p>
        </div>

        {pkgLoading && (
          <div className="pkg-loading">
            <div className="pkg-loading-dots"><span /><span /><span /></div>
            <p>Loading experiences…</p>
          </div>
        )}

        {!pkgLoading && livePackages.length > 0 && (
          <div className="packages-grid-live">
            {livePackages.map((pkg) => {
              const badgeColor = BADGE_COLORS[pkg.badge] || '';
              const catIcon = CATEGORY_ICONS[pkg.category] || '🎯';
              const isBooked = bookedIds.has(pkg.id);
              return (
                <div key={pkg.id} className="pkg-card-live glass">
                  {pkg.badge && (
                    <div className="pkg-badge-live" style={{ background: badgeColor }}>
                      {pkg.badge}
                    </div>
                  )}
                  <div className="pkg-category-tag">
                    {catIcon} {pkg.category}
                  </div>
                  <h4 className="pkg-title-live">{pkg.name}</h4>
                  <div className="pkg-location">
                    <span>📍 {pkg.district}</span>
                    <span className="pkg-dot">·</span>
                    <span>{pkg.venue}</span>
                  </div>
                  <p className="pkg-desc-live">{pkg.description}</p>

                  <div className="pkg-includes-list">
                    {pkg.includes.map((inc, i) => (
                      <span key={i} className="pkg-include-chip">✓ {inc}</span>
                    ))}
                  </div>

                  <div className="pkg-meta-row">
                    <div className="pkg-rating-row">
                      <StarRating rating={pkg.rating} />
                      <span className="pkg-rating-val">{pkg.rating}</span>
                      <span className="pkg-reviews">({pkg.reviews.toLocaleString()} reviews)</span>
                    </div>
                    <div className="pkg-duration-tag">⏱️ {pkg.duration}</div>
                  </div>

                  <div className="pkg-avail">🗓️ {pkg.availability}</div>

                  <div className="pkg-footer-live">
                    <div className="pkg-price-live">
                      <span className="price-amount">${pkg.price}</span>
                      <span className="price-per"> / person</span>
                    </div>
                    <button
                      className={`pkg-book-btn ${isBooked ? 'booked' : ''}`}
                      onClick={() => !isBooked && setSelectedPkg(pkg)}
                      disabled={isBooked}
                    >
                      {isBooked ? '✓ Reserved' : 'Book Now'}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Budget Breakdown */}
      <div className="budget-section glass">
        <h3>💰 Financial Optimization</h3>
        <table className="budget-table">
          <thead>
            <tr>
              <th>Category</th>
              <th>Details</th>
              <th>Local Cost</th>
              <th>USD Equivalent</th>
            </tr>
          </thead>
          <tbody>
            {itinerary.budget_breakdown.map((item, idx) => (
              <tr key={idx}>
                <td>{item.category}</td>
                <td>{item.description}</td>
                <td>{item.local_cost.toLocaleString()}</td>
                <td>${item.usd_cost.toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr>
              <td colSpan={3}>Total Estimated Investment</td>
              <td className="total-cell">${itinerary.total_cost_usd.toLocaleString()}</td>
            </tr>
          </tfoot>
        </table>
      </div>

      {/* Booking Modal */}
      {selectedPkg && (
        <BookModal
          pkg={selectedPkg}
          onClose={() => setSelectedPkg(null)}
          onConfirm={(name, email) => {
            handleConfirmBooking(selectedPkg, name, email);
          }}
        />
      )}
    </div>
  );
};

export default ItineraryDisplay;
