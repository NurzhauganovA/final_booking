import { apiGetJson, apiPostJson } from './client';

export interface BookingOutDTO {
  id: number;
  room_type_id: number;
  room_type_name: string;
  hotel_name: string;
  check_in: string;
  check_out: string;
  num_rooms: number;
  adults: number;
  children: number;
  status: string;
  total_price: string;
  currency: string;
  guest_special_requests: string | null;
  contact_email: string | null;
  contact_phone: string | null;
  created_at: string | null;
}

export interface CheckoutInfoDTO {
  booking_id: number;
  status: string;
  amount: string;
  currency: string;
  room_type_name: string;
  hotel_name: string;
  check_in: string;
  check_out: string;
}

export interface PaymentOutDTO {
  id: number;
  booking_id: number;
  amount: string;
  currency: string;
  status: string;
  provider: string;
  pan_masked: string;
  pan_last_four: string;
  pan_bin: string | null;
  cardholder_name: string;
  exp_month: number;
  exp_year: number;
  failure_reason: string | null;
  created_at: string | null;
}

export interface TestPaymentDTO {
  card_number: string;
  cardholder_name: string;
  exp_month: number;
  exp_year: number;
}

export interface BookingCreateDTO {
  room_type_id: number;
  check_in: string;
  check_out: string;
  num_rooms: number;
  adults: number;
  children: number;
  guest_special_requests?: string | null;
  contact_email?: string | null;
  contact_phone?: string | null;
}

export async function createBooking(body: BookingCreateDTO, token: string): Promise<BookingOutDTO> {
  return apiPostJson<BookingOutDTO>('/api/bookings', body, token);
}

export async function fetchBookingCheckout(bookingId: number, token: string): Promise<CheckoutInfoDTO> {
  return apiGetJson<CheckoutInfoDTO>(`/api/bookings/${bookingId}/payment`, token);
}

export async function postTestPayment(
  bookingId: number,
  body: TestPaymentDTO,
  token: string,
): Promise<PaymentOutDTO> {
  return apiPostJson<PaymentOutDTO>(`/api/bookings/${bookingId}/payment/test`, body, token);
}

export async function listMyBookings(token: string): Promise<BookingOutDTO[]> {
  return apiGetJson<BookingOutDTO[]>('/api/bookings/me', token);
}

export async function cancelBooking(id: number, token: string): Promise<BookingOutDTO> {
  return apiPostJson<BookingOutDTO>(`/api/bookings/${id}/cancel`, {}, token);
}
