import { useEffect, useState, type FormEvent } from 'react';
import { Link, Navigate, useNavigate, useParams } from 'react-router-dom';
import { ScrollToTop, CheckIn, CheckOut } from '@/components';
import { createBooking, fetchRoomDetail, fetchRoomAvailability } from '@/api';
import { useAuth } from '@/context/AuthContext';
import { useSearchDates } from '@/context/SearchDatesContext';
import type { RoomDetailDTO } from '@/types/api';
import { formatMoney } from '@/lib/formatMoney';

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

export default function BookRoom() {
  const { roomTypeId } = useParams<{ roomTypeId: string }>();
  const id = Number(roomTypeId);
  const { token, user, loading: authLoading } = useAuth();
  const navigate = useNavigate();
  const { checkIn, checkOut } = useSearchDates();

  const [detail, setDetail] = useState<RoomDetailDTO | null>(null);
  const [loadErr, setLoadErr] = useState<string | null>(null);
  const [numRooms, setNumRooms] = useState(1);
  const [adults, setAdults] = useState(2);
  const [children, setChildren] = useState(0);
  const [requests, setRequests] = useState('');
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [excludeDates, setExcludeDates] = useState<Date[]>([]);

  useEffect(() => {
    if (!Number.isFinite(id) || id <= 0) return;
    let cancelled = false;
    (async () => {
      try {
        const d = await fetchRoomDetail(id);
        if (!cancelled) setDetail(d);
      } catch (e) {
        if (!cancelled) setLoadErr(e instanceof Error ? e.message : 'Failed to load');
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [id]);

  useEffect(() => {
    if (!Number.isFinite(id) || id <= 0) return;
    let cancelled = false;
    const from = startOfToday();
    const to = new Date(from);
    to.setDate(to.getDate() + 400);
    (async () => {
      try {
        const data = await fetchRoomAvailability(id, toIsoDate(from), toIsoDate(to));
        if (cancelled) return;
        const ex = data.nightly
          .filter((n) => n.available_units <= 0)
          .map((n) => parseApiDate(n.date));
        setExcludeDates(ex);
      } catch {
        if (!cancelled) setExcludeDates([]);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [id]);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (busy) return;
    if (!token || !detail || !checkIn || !checkOut) {
      setSubmitErr('Choose check-in and check-out dates on the home page or below (open calendar).');
      return;
    }
    if (checkOut <= checkIn) {
      setSubmitErr('Check-out must be after check-in.');
      return;
    }
    setSubmitErr(null);
    setBusy(true);
    try {
      const newBooking = await createBooking(
        {
          room_type_id: id,
          check_in: toIsoDate(checkIn),
          check_out: toIsoDate(checkOut),
          num_rooms: numRooms,
          adults,
          children,
          guest_special_requests: requests.trim() || null,
          contact_email: user?.email ?? null,
        },
        token,
      );
      navigate(`/pay/${newBooking.id}`, { replace: true });
    } catch (ex) {
      setSubmitErr(ex instanceof Error ? ex.message : 'Booking failed');
    } finally {
      setBusy(false);
    }
  };

  if (!Number.isFinite(id) || id <= 0) {
    return (
      <section className="pt-28 container mx-auto px-4">
        <p>Invalid room.</p>
      </section>
    );
  }

  if (authLoading) {
    return (
      <section className="pt-28 pb-24 min-h-screen bg-grey-50">
        <ScrollToTop />
        <div className="container mx-auto max-w-2xl px-4 text-center">
          <p>Loading…</p>
        </div>
      </section>
    );
  }

  if (!token) {
    return <Navigate to="/login" replace state={{ from: `/book/${id}` }} />;
  }

  if (loadErr || !detail) {
    return (
      <section className="pt-28 container mx-auto px-4">
        <ScrollToTop />
        <p>{loadErr ?? 'Loading…'}</p>
        <Link to="/" className="text-accent underline">
          Back to listings
        </Link>
      </section>
    );
  }

  const nights =
    checkIn && checkOut ? Math.max(0, Math.round((checkOut.getTime() - checkIn.getTime()) / 86400000)) : 0;
  const est =
    nights > 0
      ? formatMoney(Number(detail.base_price_per_night) * nights * numRooms, detail.currency)
      : '—';

  return (
    <section className="pt-28 pb-24 min-h-screen bg-grey-50">
      <ScrollToTop />
      <div className="container mx-auto max-w-2xl px-4">
        <p className="font-tertiary uppercase tracking-[4px] text-sm text-grey-500 mb-2">{detail.hotel_name}</p>
        <h1 className="h2 mb-2">{detail.name}</h1>
        <p className="text-grey-600 mb-8">{detail.tagline}</p>

        <form onSubmit={onSubmit} className="bg-white shadow-lg p-8 space-y-5">
          {submitErr && <p className="text-sm text-red-600">{submitErr}</p>}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 min-h-[56px]">
            <CheckIn minDate={startOfToday()} excludeDates={excludeDates} />
            <CheckOut />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium mb-1">Rooms</label>
              <input
                type="number"
                min={1}
                max={20}
                className="w-full border px-3 py-2"
                value={numRooms}
                onChange={(e) => setNumRooms(Number(e.target.value))}
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Adults</label>
              <input
                type="number"
                min={1}
                className="w-full border px-3 py-2"
                value={adults}
                onChange={(e) => setAdults(Number(e.target.value))}
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Children</label>
              <input
                type="number"
                min={0}
                className="w-full border px-3 py-2"
                value={children}
                onChange={(e) => setChildren(Number(e.target.value))}
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Estimated total</label>
              <p className="py-2 font-semibold">{est}</p>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium mb-1" htmlFor="req">
              Special requests
            </label>
            <textarea
              id="req"
              rows={4}
              className="w-full border px-3 py-2"
              placeholder="Late arrival, floor preference, allergies…"
              value={requests}
              onChange={(e) => setRequests(e.target.value)}
            />
          </div>

          <button type="submit" className="btn btn-primary w-full" disabled={busy}>
            {busy ? 'Confirming…' : 'Confirm booking'}
          </button>
          <Link to={`/room/${id}`} className="block text-center text-sm text-accent underline">
            Back to room details
          </Link>
        </form>
      </div>
    </section>
  );
}
