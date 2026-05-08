import React, { useState } from 'react';

interface PreferenceFormProps {
  onSubmit: (data: any) => void;
  onDestinationChange: (dest: string) => void;
  loading: boolean;
}

const LABEL_ICONS: Record<string, string> = {
  destination: '📍',
  duration:    '📅',
  budget:      '💰',
  adventure:   '⚡',
  pace:        '🚀',
};

const PreferenceForm: React.FC<PreferenceFormProps> = ({ onSubmit, onDestinationChange, loading }) => {
  const [formData, setFormData] = useState({
    destination: '',
    duration_days: 7,
    preferences: {
      adventure_level: 'high',
      culinary_focus: ['Local Cuisine', 'Fine Dining'],
      pace: 'balanced'
    },
    constraints: {
      budget_limit: 5000,
      mobility_requirements: '',
      dietary_restrictions: []
    }
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <form className="preference-form stagger-entry" onSubmit={handleSubmit}>
      <div className="form-header">
        <h2>🌍 Plan Your Escape</h2>
        <p>Tell the AI engine where you want to go.</p>
      </div>

      <div className="form-group">
        <label>{LABEL_ICONS.destination} Destination</label>
        <input
          type="text"
          placeholder="e.g. Bali, Paris, Santorini…"
          value={formData.destination}
          onChange={(e) => {
            const val = e.target.value;
            setFormData({ ...formData, destination: val });
            onDestinationChange(val);
          }}
          required
        />
      </div>

      <div className="form-row">
        <div className="form-group">
          <label>{LABEL_ICONS.duration} Duration (Days)</label>
          <input
            type="number"
            min="1"
            max="30"
            value={formData.duration_days}
            onChange={(e) => setFormData({ ...formData, duration_days: parseInt(e.target.value) })}
          />
        </div>
        <div className="form-group">
          <label>{LABEL_ICONS.budget} Budget (USD)</label>
          <input
            type="number"
            step="500"
            min="500"
            value={formData.constraints.budget_limit}
            onChange={(e) => setFormData({
              ...formData,
              constraints: { ...formData.constraints, budget_limit: parseFloat(e.target.value) }
            })}
          />
        </div>
      </div>

      <div className="form-group">
        <label>{LABEL_ICONS.adventure} Adventure Intensity</label>
        <select
          value={formData.preferences.adventure_level}
          onChange={(e) => setFormData({
            ...formData,
            preferences: { ...formData.preferences, adventure_level: e.target.value }
          })}
        >
          <option value="low">🌅 Low — Relaxation First</option>
          <option value="medium">🏄 Medium — Balanced Exploration</option>
          <option value="high">🔥 High — Adrenaline & Discovery</option>
        </select>
      </div>

      <div className="form-group">
        <label>{LABEL_ICONS.pace} Travel Pace</label>
        <select
          value={formData.preferences.pace}
          onChange={(e) => setFormData({
            ...formData,
            preferences: { ...formData.preferences, pace: e.target.value }
          })}
        >
          <option value="slow">🐢 Slow — Deep Immersion</option>
          <option value="balanced">⚖️ Balanced — Optimal Flow</option>
          <option value="fast">⚡ Fast — Maximize Sightseeing</option>
        </select>
      </div>

      <button className="primary-btn" type="submit" disabled={loading || !formData.destination.trim()}>
        {loading ? '⏳ Designing Your Escape…' : '✈️ Generate My Itinerary'}
      </button>
    </form>
  );
};

export default PreferenceForm;
