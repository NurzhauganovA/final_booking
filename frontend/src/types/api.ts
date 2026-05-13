/** JSON shape from `GET /api/catalog/rooms` (snake_case matches FastAPI defaults). */
export interface RoomCardDTO {
  id: number;
  hotel_slug: string;
  hotel_name: string;
  name: string;
  description: string;
  size_sqm: number | null;
  max_occupancy: number;
  base_price_per_night: string;
  currency: string;
  image: string;
  image_lg: string;
  amenity_names: string[];
}

/** JSON shape from `GET /api/catalog/rooms/{id}`. */
export interface RoomDetailDTO extends RoomCardDTO {
  tagline: string | null;
  hotel_description: string;
  address_line: string;
  city: string;
  country: string;
  check_in_from: string;
  check_out_until: string;
  cancellation_policy: string;
  cancellation_label: string;
  meal_plan_hint: string | null;
  hotel_rules: string[];
}
