import type { FormEvent } from 'react';
import type { Room } from './room';

/** Room context state and actions exposed to consumers via useRoomContext(). */
export interface RoomContextValue {
  rooms: Room[];
  loading: boolean;
  loadError: string | null;
  adults: string;
  setAdults: (value: string) => void;
  kids: string;
  setKids: (value: string) => void;
  handleCheck: (e: FormEvent) => void;
  resetRoomFilterData: () => void;
}
