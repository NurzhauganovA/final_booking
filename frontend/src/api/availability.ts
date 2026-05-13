import { apiGetJson, apiPostJson } from './client';

export interface NightlyDTO {
  date: string;
  sold_units: number;
  total_units: number;
  available_units: number;
}

export interface AvailabilityDTO {
  room_type_id: number;
  nightly: NightlyDTO[];
}

export async function fetchRoomAvailability(
  roomTypeId: number,
  fromIso?: string,
  toIso?: string,
): Promise<AvailabilityDTO> {
  const q = new URLSearchParams();
  if (fromIso) q.set('from', fromIso);
  if (toIso) q.set('to', toIso);
  const suffix = q.toString() ? `?${q}` : '';
  return apiGetJson<AvailabilityDTO>(`/api/catalog/rooms/${roomTypeId}/availability${suffix}`);
}
