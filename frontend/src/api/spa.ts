import { apiGetJson, apiPostJson } from './client';
import type { ServiceCheckoutDTO, ServicePaymentOutDTO } from './restaurant';

export interface SpaTreatmentDTO {
  id: number;
  name: string;
  description: string;
  duration_minutes: number;
  price: string;
  currency: string;
}

export interface SpaBookingOutDTO {
  id: number;
  treatment_name: string;
  duration_minutes: number;
  start_at: string;
  status: string;
  total_price: string;
  currency: string;
  notes: string | null;
  created_at: string | null;
}

export interface SpaBookingCreateDTO {
  treatment_id: number;
  start_at: string;
  notes?: string | null;
}

export async function fetchSpaTreatments(): Promise<SpaTreatmentDTO[]> {
  return apiGetJson<SpaTreatmentDTO[]>('/api/spa/treatments');
}

export async function createSpaBooking(body: SpaBookingCreateDTO, token: string): Promise<SpaBookingOutDTO> {
  return apiPostJson<SpaBookingOutDTO>('/api/spa/bookings', body, token);
}

export async function listMySpaBookings(token: string): Promise<SpaBookingOutDTO[]> {
  return apiGetJson<SpaBookingOutDTO[]>('/api/spa/bookings/me', token);
}

export async function fetchSpaCheckout(bookingId: number, token: string): Promise<ServiceCheckoutDTO> {
  return apiGetJson<ServiceCheckoutDTO>(`/api/spa/bookings/${bookingId}/payment`, token);
}

export async function postSpaTestPayment(
  bookingId: number,
  body: {
    card_number: string;
    cardholder_name: string;
    exp_month: number;
    exp_year: number;
  },
  token: string,
): Promise<ServicePaymentOutDTO> {
  return apiPostJson<ServicePaymentOutDTO>(`/api/spa/bookings/${bookingId}/payment/test`, body, token);
}

export async function cancelSpaBooking(id: number, token: string): Promise<SpaBookingOutDTO> {
  return apiPostJson<SpaBookingOutDTO>(`/api/spa/bookings/${id}/cancel`, {}, token);
}
