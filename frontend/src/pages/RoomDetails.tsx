import { useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { FaCheck } from 'react-icons/fa';
import {
  AdultsDropdown,
  CheckIn,
  CheckOut,
  KidsDropdown,
  ScrollToTop,
} from '@/components';
import { fetchRoomDetail, fetchRoomAvailability } from '@/api';
import { useRoomContext } from '@/context/RoomContext';
import { hotelRules } from '@/data';
import { facilitiesFromAmenityNames } from '@/lib/facilitiesFromAmenities';
import { formatMoney } from '@/lib/formatMoney';
import type { Facility } from '@/types';
import type { RoomDetailDTO } from '@/types/api';
import type { AvailabilityDTO } from '@/api';

const FALLBACK_IMG =
  'https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1200&q=80';

function toIsoDate(d: Date): string {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

function parseApiDate(iso: string): Date {
  const [y, m, d] = iso.split('-').map(Number);
  return new Date(y, (m || 1) - 1, d || 1, 12, 0, 0, 0);
}

function startOfToday(): Date {
  const t = new Date();
  t.setHours(0, 0, 0, 0);
  return t;
}

/**
 * Room detail page: loads `GET /api/catalog/rooms/:id` for deep links; merges list cache when available.
 */
export default function RoomDetails() {
  const { id } = useParams<{ id: string }>();
  const { rooms } = useRoomContext();
  const numericId = Number(id);
  const fromList = Number.isFinite(numericId) ? rooms.find((r) => r.id === numericId) : undefined;

  const [detail, setDetail] = useState<RoomDetailDTO | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [availability, setAvailability] = useState<AvailabilityDTO | null>(null);
  const [availLoading, setAvailLoading] = useState(false);
  const [availError, setAvailError] = useState<string | null>(null);
  const [heroSrc, setHeroSrc] = useState<string>('');
  const [bodySrc, setBodySrc] = useState<string>('');

  useEffect(() => {
    if (!Number.isFinite(numericId) || numericId <= 0) {
      setLoading(false);
      setLoadError('Invalid room link');
      return;
    }

    let cancelled = false;
    setDetail(null);
    (async () => {
      setLoading(true);
      setLoadError(null);
      try {
        const data = await fetchRoomDetail(numericId);
        if (!cancelled) setDetail(data);
      } catch (e) {
        if (!cancelled) {
          setLoadError(e instanceof Error ? e.message : 'Failed to load room');
          setDetail(null);
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [numericId]);

  useEffect(() => {
    if (!Number.isFinite(numericId) || numericId <= 0) return;
    let cancelled = false;
    const from = startOfToday();
    const to = new Date(from);
    to.setDate(to.getDate() + 400);
    (async () => {
      setAvailLoading(true);
      setAvailError(null);
      try {
        const data = await fetchRoomAvailability(numericId, toIsoDate(from), toIsoDate(to));
        if (!cancelled) setAvailability(data);
      } catch (e) {
        if (!cancelled) {
          setAvailError(e instanceof Error ? e.message : 'Could not load availability');
          setAvailability(null);
        }
      } finally {
        if (!cancelled) setAvailLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [numericId]);

  const facilities: Facility[] = useMemo(() => {
    if (detail?.amenity_names?.length) {
      return facilitiesFromAmenityNames(detail.amenity_names);
    }
    return fromList?.facilities ?? [];
  }, [detail, fromList]);

  const rules = useMemo(() => {
    if (detail?.hotel_rules?.length) {
      return detail.hotel_rules.map((r) => ({ rules: r }));
    }
    return hotelRules;
  }, [detail]);

  const excludeDates = useMemo(() => {
    if (!availability?.nightly?.length) return [];
    return availability.nightly
      .filter((n) => n.available_units <= 0)
      .map((n) => parseApiDate(n.date));
  }, [availability]);

  const minDateCheckIn = useMemo(() => startOfToday(), []);

  const previewNights = useMemo(() => {
    if (!availability?.nightly?.length) return [];
    return availability.nightly.slice(0, 21);
  }, [availability]);

  const rawImageLg = detail?.image_lg ?? fromList?.imageLg ?? '';
  const displayImage = rawImageLg || FALLBACK_IMG;

  useEffect(() => {
    setHeroSrc(displayImage);
    setBodySrc(displayImage);
  }, [displayImage]);

  if (!Number.isFinite(numericId) || numericId <= 0) {
    return (
      <section>
        <ScrollToTop />
        <div className="container mx-auto max-w-7xl py-24 text-center">
          <p>Invalid room link.</p>
        </div>
      </section>
    );
  }

  if (loading && !detail && !fromList) {
    return (
      <section>
        <ScrollToTop />
        <div className="container mx-auto max-w-7xl py-24 text-center">
          <p>Loading…</p>
        </div>
      </section>
    );
  }

  if (!loading && !detail && !fromList) {
    return (
      <section>
        <ScrollToTop />
        <div className="container mx-auto max-w-7xl py-24 text-center">
          <p>{loadError ?? 'Room not found.'}</p>
        </div>
      </section>
    );
  }

  const title = detail?.name ?? fromList?.name;
  const description = detail?.description ?? fromList?.description;
  const hotelBlurb = detail?.hotel_description;
  const tagline = detail?.tagline;
  const price = detail ? Number(detail.base_price_per_night) : fromList?.price;
  const currency = detail?.currency ?? fromList?.currency ?? 'USD';

  if (!title) {
    return (
      <section>
        <ScrollToTop />
        <div className="container mx-auto max-w-7xl py-24 text-center">
          <p>Room not found.</p>
        </div>
      </section>
    );
  }

  const priceLabel = price != null ? formatMoney(price, currency) : '—';

  return (
    <section>
      <ScrollToTop />
      <div
        className="h-[560px] relative flex justify-center items-center bg-cover bg-center bg-grey-200"
        style={{ backgroundImage: `url(${heroSrc})` }}
      >
        <img src={heroSrc} alt="" className="hidden" aria-hidden onError={() => setHeroSrc(FALLBACK_IMG)} />
        <div className="absolute w-full h-full bg-black/70" />
        <div className="z-20 text-center text-white px-4">
          <p className="font-tertiary uppercase tracking-[6px] text-sm mb-2 opacity-90">
            {detail?.hotel_name ?? fromList?.hotelName ?? 'Property'}
          </p>
          <h1 className="text-4xl md:text-6xl font-primary">{title}</h1>
          {tagline && <p className="mt-4 max-w-2xl mx-auto text-base md:text-lg opacity-90">{tagline}</p>}
        </div>
      </div>
      <div className="container mx-auto max-w-7xl">
        {loadError && fromList && (
          <p className="mt-6 text-sm text-amber-800 bg-amber-50 border border-amber-200 rounded px-3 py-2">
            Showing cached list data — API detail failed: {loadError}
          </p>
        )}
        {loading && !detail && <p className="mt-6 text-center text-grey-500">Loading details…</p>}
        <div className="flex flex-col lg:flex-row lg:gap-x-8 h-full py-24">
          <div className="w-full h-full text-justify">
            <h2 className="h2">{title}</h2>
            <p className="mb-4">{description}</p>
            {hotelBlurb && <p className="mb-8 text-grey-600">{hotelBlurb}</p>}
            {!hotelBlurb && <p className="mb-8" />}
            <img
              className="mb-8 w-full max-h-[480px] object-cover bg-grey-100"
              src={bodySrc}
              alt={title}
              onError={() => setBodySrc(FALLBACK_IMG)}
            />

            <div className="mb-12 rounded border border-grey-200 bg-grey-50 p-6">
              <h3 className="h3 mb-2">Availability</h3>
              <p className="text-sm text-grey-600 mb-4">
                Nights with no free units are disabled in the check-in calendar. Data from the API for this room
                type (~next 21 nights shown).
              </p>
              {availLoading && <p className="text-sm text-grey-500">Loading availability…</p>}
              {availError && <p className="text-sm text-red-600">{availError}</p>}
              {!availLoading && !availError && previewNights.length > 0 && (
                <ul className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2 text-sm">
                  {previewNights.map((n) => (
                    <li
                      key={n.date}
                      className={`rounded px-2 py-1.5 border ${
                        n.available_units > 0
                          ? 'border-green-200 bg-green-50 text-green-900'
                          : 'border-red-200 bg-red-50 text-red-900'
                      }`}
                    >
                      <span className="font-medium">{n.date}</span>
                      <span className="block text-xs opacity-90">
                        {n.available_units > 0
                          ? `${n.available_units} free / ${n.total_units}`
                          : 'Sold out'}
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <div className="mt-12">
              <h3 className="h3 mb-3">Amenities</h3>
              <div className="grid grid-cols-3 gap-6 mb-12">
                {facilities.map((item: Facility, index: number) => {
                  const Icon = item.icon;
                  return (
                    <div key={index} className="flex items-center gap-x-3 flex-1">
                      <div className="text-3xl text-accent">
                        <Icon />
                      </div>
                      <div className="text-base">{item.name}</div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
          <div className="w-full lg:max-w-xs h-full">
            <div className="py-8 px-6 bg-accent/20 mb-12 w-full">
              <div className="flex flex-col space-y-4 mb-4 w-full">
                <h3>Your reservation</h3>
                <div className="h-[60px] w-full">
                  <CheckIn
                    popperPlacement="bottom-end"
                    popperFullWidth
                    minDate={minDateCheckIn}
                    excludeDates={excludeDates}
                  />
                </div>
                <div className="h-[60px] w-full">
                  <CheckOut popperPlacement="bottom-end" popperFullWidth />
                </div>
                <div className="h-[60px] w-full">
                  <AdultsDropdown />
                </div>
                <div className="h-[60px] w-full">
                  <KidsDropdown />
                </div>
              </div>
              <Link to={`/book/${numericId}`} className="btn btn-lg btn-primary w-full text-center block">
                Book now for {priceLabel}
              </Link>
              {detail?.cancellation_label && (
                <p className="mt-3 text-xs text-grey-600">{detail.cancellation_label}</p>
              )}
            </div>
            <div>
              <h3 className="h3">Stay rules</h3>
              <p className="mb-6 text-justify text-sm text-grey-600">
                {detail?.address_line
                  ? `${detail.address_line}, ${detail.city}, ${detail.country}`
                  : 'Policies and times may vary by rate — confirm at checkout.'}
              </p>
              <ul className="flex flex-col gap-y-4">
                {rules.map(({ rules: rule }, idx) => (
                  <li key={idx} className="flex items-center gap-x-4">
                    <FaCheck className="text-accent shrink-0" />
                    <span>{rule}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
