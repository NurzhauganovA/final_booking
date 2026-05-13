import { apiGetJson } from '@/api/client';
import type { RoomCardDTO, RoomDetailDTO } from '@/types/api';

export async function fetchRoomCards(guests?: number): Promise<RoomCardDTO[]> {
  const q =
    guests != null && guests >= 1 ? `?guests=${encodeURIComponent(String(guests))}` : '';
  return apiGetJson<RoomCardDTO[]>(`/api/catalog/rooms${q}`);
}

export async function fetchRoomDetail(roomTypeId: number): Promise<RoomDetailDTO> {
  return apiGetJson<RoomDetailDTO>(`/api/catalog/rooms/${roomTypeId}`);
}
