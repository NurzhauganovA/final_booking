import { createContext, useCallback, useContext, useEffect, useState, type FormEvent, type ReactNode } from 'react';
import { fetchRoomCards, mapRoomCardToRoom } from '@/api';
import type { RoomContextValue } from '../types';

const RoomInfo = createContext<RoomContextValue | null>(null);

/**
 * RoomContext loads stay cards from the FastAPI catalog (`/api/catalog/rooms`),
 * keeps guest counts, and refetches when the user clicks "Check Now" (capacity filter).
 */
export function RoomContext({ children }: { children: ReactNode }) {
  const [rooms, setRooms] = useState<RoomContextValue['rooms']>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [adults, setAdults] = useState('1 Adult');
  const [kids, setKids] = useState('0 Kid');
  const [total, setTotal] = useState(0);

  const loadRooms = useCallback(async (minGuests?: number) => {
    setLoading(true);
    setLoadError(null);
    try {
      const cards = await fetchRoomCards(minGuests);
      setRooms(cards.map(mapRoomCardToRoom));
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to load stays';
      setLoadError(message);
      setRooms([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadRooms();
  }, [loadRooms]);

  useEffect(() => {
    setTotal(+adults[0] + +kids[0]);
  }, [adults, kids]);

  const resetRoomFilterData = () => {
    setAdults('1 Adult');
    setKids('0 Kid');
    void loadRooms(undefined);
  };

  const handleCheck = (e: FormEvent) => {
    e.preventDefault();
    const minGuests = Math.max(1, total);
    void loadRooms(minGuests);
  };

  const value: RoomContextValue = {
    rooms,
    loading,
    loadError,
    adults,
    setAdults,
    kids,
    setKids,
    handleCheck,
    resetRoomFilterData,
  };

  return <RoomInfo.Provider value={value}>{children}</RoomInfo.Provider>;
}

/* eslint-disable react-refresh/only-export-components -- context + hook in same file is a common pattern */
export function useRoomContext(): RoomContextValue {
  const ctx = useContext(RoomInfo);
  if (!ctx) throw new Error('useRoomContext must be used within RoomContext');
  return ctx;
}
