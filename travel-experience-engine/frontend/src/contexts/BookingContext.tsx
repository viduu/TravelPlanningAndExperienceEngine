import React, { createContext, useContext, useState, useCallback, useEffect } from 'react';

export interface BookingItem {
  booking_id: string;
  type: 'flight' | 'hotel' | 'activity';
  item_id: string;
  item_data: Record<string, any>;
  traveler_name: string;
  traveler_email: string;
  total_price: number;
  status: 'Confirmed' | 'Cancelled';
  booked_at: string;
}

interface BookingContextType {
  bookings: BookingItem[];
  destination: string;
  setDestination: (d: string) => void;
  addBooking: (item: Omit<BookingItem, 'booking_id' | 'booked_at' | 'status'>) => BookingItem;
  cancelBooking: (id: string) => void;
  totalSpent: number;
}

const BookingContext = createContext<BookingContextType | null>(null);

const STORAGE_KEY = 'vacation_engine_bookings';

function makeId() {
  return 'BK' + Math.random().toString(36).substring(2, 10).toUpperCase();
}

export const BookingProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [bookings, setBookings] = useState<BookingItem[]>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      return saved ? JSON.parse(saved) : [];
    } catch { return []; }
  });
  const [destination, setDestination] = useState('');

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(bookings));
  }, [bookings]);

  const addBooking = useCallback((item: Omit<BookingItem, 'booking_id' | 'booked_at' | 'status'>) => {
    const booking: BookingItem = {
      ...item,
      booking_id: makeId(),
      status: 'Confirmed',
      booked_at: new Date().toISOString(),
    };
    setBookings(prev => [booking, ...prev]);
    return booking;
  }, []);

  const cancelBooking = useCallback((id: string) => {
    setBookings(prev =>
      prev.map(b => b.booking_id === id ? { ...b, status: 'Cancelled' as const } : b)
    );
  }, []);

  const totalSpent = bookings
    .filter(b => b.status === 'Confirmed')
    .reduce((sum, b) => sum + b.total_price, 0);

  return (
    <BookingContext.Provider value={{ bookings, destination, setDestination, addBooking, cancelBooking, totalSpent }}>
      {children}
    </BookingContext.Provider>
  );
};

export function useBooking() {
  const ctx = useContext(BookingContext);
  if (!ctx) throw new Error('useBooking must be used inside BookingProvider');
  return ctx;
}
