import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ScrollToTop } from '@/components';
import { cancelBooking, listMyBookings } from '@/api';
import type { BookingOutDTO } from '@/api/bookings';
import { useAuth } from '@/context/AuthContext';
import { formatMoney } from '@/lib/formatMoney';

export default function MyBookings() {
  const { token, user } = useAuth();
  const [rows, setRows] = useState<BookingOutDTO[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    if (!token) return;
    setLoading(true);
    setErr(null);
    try {
      const data = await listMyBookings(token);
      setRows(data);
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Failed to load');
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    void load();
  }, [load]);

  if (!token) {
    return (
      <section className="pt-28 container mx-auto px-4 text-center">
        <ScrollToTop />
        <p className="mb-4">Please sign in to see your bookings.</p>
        <Link to="/login" className="btn btn-primary">
          Sign in
        </Link>
      </section>
    );
  }

  return (
    <section className="pt-28 pb-24 min-h-screen bg-grey-50">
      <ScrollToTop />
      <div className="container mx-auto max-w-4xl px-4">
        <h1 className="h2 mb-2">My bookings</h1>
        <p className="text-grey-600 mb-8">{user?.full_name}</p>
        {loading && <p>Loading…</p>}
        {err && <p className="text-red-600 mb-4">{err}</p>}
        {!loading && rows.length === 0 && <p className="text-grey-600">No bookings yet.</p>}
        <ul className="space-y-4">
          {rows.map((b) => (
            <li key={b.id} className="bg-white shadow p-6 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
              <div>
                <p className="font-semibold text-lg">{b.room_type_name}</p>
                <p className="text-sm text-grey-600">{b.hotel_name}</p>
                <p className="text-sm mt-2">
                  {b.check_in} → {b.check_out} · {b.num_rooms} room(s) · {b.adults}+{b.children} guests
                </p>
                <p className="text-sm text-grey-500 mt-1">
                  Status:{' '}
                  {b.status === 'pending' ? (
                    <span className="text-amber-700 font-medium">Awaiting payment</span>
                  ) : (
                    b.status
                  )}
                </p>
                {b.guest_special_requests && (
                  <p className="text-sm mt-2 italic text-grey-700">&ldquo;{b.guest_special_requests}&rdquo;</p>
                )}
              </div>
              <div className="flex flex-col items-start md:items-end gap-2 shrink-0">
                <p className="font-primary text-xl">
                  {formatMoney(Number(b.total_price), b.currency)}
                </p>
                {b.status === 'pending' && (
                  <Link to={`/pay/${b.id}`} className="btn btn-sm btn-primary">
                    Pay now
                  </Link>
                )}
                {(b.status === 'confirmed' || b.status === 'pending') && (
                  <button
                    type="button"
                    className="btn btn-sm btn-secondary"
                    onClick={async () => {
                      if (!token || !window.confirm('Cancel this booking?')) return;
                      try {
                        await cancelBooking(b.id, token);
                        await load();
                      } catch (ex) {
                        alert(ex instanceof Error ? ex.message : 'Cancel failed');
                      }
                    }}
                  >
                    Cancel
                  </button>
                )}
              </div>
            </li>
          ))}
        </ul>
        <Link to="/" className="inline-block mt-8 text-accent underline">
          Browse more stays
        </Link>
      </div>
    </section>
  );
}
