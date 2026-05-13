import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from 'react';

export type SearchDatesValue = {
  checkIn: Date | null;
  checkOut: Date | null;
  setCheckIn: (d: Date | null) => void;
  setCheckOut: (d: Date | null) => void;
  clearDates: () => void;
};

const SearchDatesContext = createContext<SearchDatesValue | null>(null);

/** Shared check-in / check-out for hero form, room details, and booking checkout. */
export function SearchDatesProvider({ children }: { children: ReactNode }) {
  const [checkIn, setCheckInState] = useState<Date | null>(null);
  const [checkOut, setCheckOutState] = useState<Date | null>(null);

  const setCheckIn = useCallback((d: Date | null) => {
    setCheckInState(d);
    setCheckOutState((co) => {
      if (d && co && co <= d) return null;
      return co;
    });
  }, []);

  const setCheckOut = useCallback((d: Date | null) => {
    setCheckOutState(d);
  }, []);

  const clearDates = useCallback(() => {
    setCheckInState(null);
    setCheckOutState(null);
  }, []);

  const value = useMemo(
    () => ({ checkIn, checkOut, setCheckIn, setCheckOut, clearDates }),
    [checkIn, checkOut, setCheckIn, setCheckOut, clearDates],
  );

  return <SearchDatesContext.Provider value={value}>{children}</SearchDatesContext.Provider>;
}

export function useSearchDates(): SearchDatesValue {
  const ctx = useContext(SearchDatesContext);
  if (!ctx) throw new Error('useSearchDates must be used within SearchDatesProvider');
  return ctx;
}
