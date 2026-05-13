import type { IconType } from 'react-icons';

/** Single facility item (e.g. Wifi, Coffee) with name and icon for room details. Icon is a react-icons component. */
export interface Facility {
  name: string;
  icon: IconType;
}

/** Room entity: used in RoomContext, Room card, and RoomDetails page (backed by API room types). */
export interface Room {
  id: number;
  /** Owning property name from API (for subtitles / breadcrumbs). */
  hotelName?: string;
  hotelSlug?: string;
  name: string;
  description: string;
  facilities: Facility[];
  size: number;
  maxPerson: number;
  price: number;
  currency?: string;
  image: string;
  imageLg: string;
}
