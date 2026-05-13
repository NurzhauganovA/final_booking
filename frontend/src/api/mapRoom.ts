import { facilitiesFromAmenityNames } from '@/lib/facilitiesFromAmenities';
import type { Room } from '@/types';
import type { RoomCardDTO } from '@/types/api';

/** Map catalog API row to the template `Room` model used by cards and context. */
export function mapRoomCardToRoom(c: RoomCardDTO): Room {
  return {
    id: c.id,
    hotelName: c.hotel_name,
    hotelSlug: c.hotel_slug,
    name: c.name,
    description: c.description,
    facilities: facilitiesFromAmenityNames(c.amenity_names),
    size: c.size_sqm ?? 0,
    maxPerson: c.max_occupancy,
    price: Number(c.base_price_per_night),
    currency: c.currency,
    image: c.image,
    imageLg: c.image_lg,
  };
}
