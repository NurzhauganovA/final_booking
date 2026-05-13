import { BsArrowsFullscreen, BsPeople } from 'react-icons/bs';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { formatMoney } from '@/lib/formatMoney';
import type { Room as RoomType } from '../types';

const FALLBACK_IMG =
  'https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1200&q=80';

interface RoomProps {
  room: RoomType;
}

/**
 * Room card: equal-height column layout; stats sit in a full-width strip under the image (no overlap).
 */
export default function Room({ room }: RoomProps) {
  const { id, name, image, size, maxPerson, description, price, currency, hotelName } = room;
  const priceLabel = formatMoney(price, currency ?? 'USD');
  const [imgSrc, setImgSrc] = useState(image);

  return (
    <div className="bg-white shadow-2xl flex flex-col h-full min-h-[520px] group overflow-hidden">
      <div className="overflow-hidden shrink-0 aspect-[4/3] bg-grey-100">
        <img
          src={imgSrc}
          alt={name}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
          onError={() => setImgSrc(FALLBACK_IMG)}
        />
      </div>

      <div className="shrink-0 border-t border-b border-grey-100 bg-grey-50 px-4 py-3.5">
        <div className="grid grid-cols-2 gap-3 sm:gap-4 text-left max-w-[320px] mx-auto">
          <div className="flex items-start gap-2.5 min-w-0">
            <span className="text-accent shrink-0 mt-0.5">
              <BsArrowsFullscreen className="text-lg" aria-hidden />
            </span>
            <div className="min-w-0">
              <p className="font-tertiary uppercase tracking-[2px] text-[11px] text-grey-500 leading-none mb-1">
                Size
              </p>
              <p className="font-secondary font-semibold text-primary text-base leading-tight tabular-nums">
                {size} m²
              </p>
            </div>
          </div>
          <div className="flex items-start gap-2.5 min-w-0 border-l border-grey-200 pl-3 sm:pl-4">
            <span className="text-accent shrink-0 mt-0.5">
              <BsPeople className="text-xl" aria-hidden />
            </span>
            <div className="min-w-0">
              <p className="font-tertiary uppercase tracking-[2px] text-[11px] text-grey-500 leading-none mb-1">
                Sleeps up to
              </p>
              <p className="font-secondary font-semibold text-primary text-base leading-tight tabular-nums">
                {maxPerson} {maxPerson === 1 ? 'guest' : 'guests'}
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="flex flex-col flex-1 px-4 pt-5 pb-6 text-center">
        <div className="flex flex-col flex-1 min-h-0">
          <p className="font-tertiary uppercase tracking-[3px] text-xs text-grey-400 mb-1 shrink-0">
            {hotelName ?? 'Partner property'}
          </p>
          <Link to={`/room/${id}`} className="shrink-0">
            <h3 className="h3">{name}</h3>
          </Link>
          <p className="max-w-[320px] mx-auto mb-4 text-sm text-grey-700 line-clamp-3 grow">
            {description.length > 120 ? `${description.slice(0, 120)}…` : description}
          </p>
        </div>
        <Link
          to={`/room/${id}`}
          className="btn btn-secondary btn-sm max-w-[260px] mx-auto mt-auto shrink-0"
        >
          Book now from {priceLabel}
        </Link>
      </div>
    </div>
  );
}
