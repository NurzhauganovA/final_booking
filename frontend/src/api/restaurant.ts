import { apiGetJson, apiPostJson } from './client';

export interface MenuItemDTO {
  id: number;
  name: string;
  description: string;
  price: string;
  currency: string;
}

export interface MenuCategoryDTO {
  id: number;
  name: string;
  sort_order: number;
  items: MenuItemDTO[];
}

export interface RestaurantLineDTO {
  menu_item_name: string;
  quantity: number;
  unit_price: string;
  line_total: string;
}

export interface RestaurantBookingOutDTO {
  id: number;
  booking_date: string;
  booking_time: string;
  party_size: number;
  status: string;
  total_price: string;
  currency: string;
  notes: string | null;
  lines: RestaurantLineDTO[];
  created_at: string | null;
}

export interface RestaurantBookingCreateDTO {
  booking_date: string;
  booking_time: string;
  party_size: number;
  notes?: string | null;
  lines: { menu_item_id: number; quantity: number }[];
}

export interface ServiceCheckoutDTO {
  kind: 'restaurant' | 'spa';
  booking_id: number;
  status: string;
  amount: string;
  currency: string;
  title: string;
  subtitle: string;
}

export interface ServicePaymentOutDTO {
  id: number;
  restaurant_booking_id: number | null;
  spa_booking_id: number | null;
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

export async function fetchRestaurantMenu(): Promise<MenuCategoryDTO[]> {
  return apiGetJson<MenuCategoryDTO[]>('/api/restaurant/menu');
}

export async function createRestaurantBooking(
  body: RestaurantBookingCreateDTO,
  token: string,
): Promise<RestaurantBookingOutDTO> {
  return apiPostJson<RestaurantBookingOutDTO>('/api/restaurant/bookings', body, token);
}

export async function listMyRestaurantBookings(token: string): Promise<RestaurantBookingOutDTO[]> {
  return apiGetJson<RestaurantBookingOutDTO[]>('/api/restaurant/bookings/me', token);
}

export async function fetchRestaurantCheckout(bookingId: number, token: string): Promise<ServiceCheckoutDTO> {
  return apiGetJson<ServiceCheckoutDTO>(`/api/restaurant/bookings/${bookingId}/payment`, token);
}

export async function postRestaurantTestPayment(
  bookingId: number,
  body: {
    card_number: string;
    cardholder_name: string;
    exp_month: number;
    exp_year: number;
  },
  token: string,
): Promise<ServicePaymentOutDTO> {
  return apiPostJson<ServicePaymentOutDTO>(`/api/restaurant/bookings/${bookingId}/payment/test`, body, token);
}

export async function cancelRestaurantBooking(id: number, token: string): Promise<RestaurantBookingOutDTO> {
  return apiPostJson<RestaurantBookingOutDTO>(`/api/restaurant/bookings/${id}/cancel`, {}, token);
}
