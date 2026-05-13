import { useCallback, useEffect, useMemo, useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ScrollToTop } from '@/components';
import { createRestaurantBooking, fetchRestaurantMenu } from '@/api/restaurant';
import type { MenuCategoryDTO, MenuItemDTO } from '@/api/restaurant';
import { useAuth } from '@/context/AuthContext';
import { formatMoney } from '@/lib/formatMoney';

const HERO =
  'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=1600&q=80';

function tomorrowISO(): string {
  const d = new Date();
  d.setDate(d.getDate() + 1);
  return d.toISOString().slice(0, 10);
}

export default function Restaurant() {
  const { token } = useAuth();
  const navigate = useNavigate();
  const [categories, setCategories] = useState<MenuCategoryDTO[]>([]);
  const [menuErr, setMenuErr] = useState<string | null>(null);
  const [menuLoading, setMenuLoading] = useState(true);
  const [cart, setCart] = useState<Record<number, number>>({});
  const [bookingDate, setBookingDate] = useState(tomorrowISO);
  const [bookingTime, setBookingTime] = useState('19:00');
  const [partySize, setPartySize] = useState(2);
  const [notes, setNotes] = useState('');
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const loadMenu = useCallback(async () => {
    setMenuLoading(true);
    setMenuErr(null);
    try {
      const data = await fetchRestaurantMenu();
      setCategories(data);
    } catch (e) {
      setMenuErr(e instanceof Error ? e.message : 'Could not load menu');
    } finally {
      setMenuLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadMenu();
  }, [loadMenu]);

  const itemsById = useMemo(() => {
    const m = new Map<number, MenuItemDTO>();
    for (const c of categories) {
      for (const it of c.items) m.set(it.id, it);
    }
    return m;
  }, [categories]);

  const cartLines = useMemo(() => {
    return Object.entries(cart)
      .filter(([, q]) => q > 0)
      .map(([id, quantity]) => ({ menu_item_id: Number(id), quantity }));
  }, [cart]);

  const cartTotal = useMemo(() => {
    let sum = 0;
    let currency = 'EUR';
    for (const line of cartLines) {
      const it = itemsById.get(line.menu_item_id);
      if (!it) continue;
      currency = it.currency;
      sum += Number(it.price) * line.quantity;
    }
    return { sum, currency };
  }, [cartLines, itemsById]);

  const setQty = (itemId: number, q: number) => {
    setCart((prev) => {
      const next = { ...prev };
      if (q <= 0) delete next[itemId];
      else next[itemId] = Math.min(20, q);
      return next;
    });
  };

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setSubmitErr(null);
    if (!token) {
      navigate('/login', { state: { from: '/restaurant' } });
      return;
    }
    if (cartLines.length === 0) {
      setSubmitErr('Choose at least one dish from the menu.');
      return;
    }
    setSubmitting(true);
    try {
      const booking = await createRestaurantBooking(
        {
          booking_date: bookingDate,
          booking_time: bookingTime,
          party_size: partySize,
          notes: notes.trim() || null,
          lines: cartLines,
        },
        token,
      );
      navigate(`/pay/restaurant/${booking.id}`, { replace: true });
    } catch (ex) {
      setSubmitErr(ex instanceof Error ? ex.message : 'Booking failed');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section>
      <ScrollToTop />
      <div
        className="pt-28 min-h-[380px] flex items-end bg-cover bg-center relative"
        style={{ backgroundImage: `url(${HERO})` }}
      >
        <div className="absolute inset-0 bg-black/65" />
        <div className="container mx-auto max-w-7xl px-4 pb-12 relative z-10 text-white">
          <p className="font-tertiary uppercase tracking-[6px] text-sm mb-2 opacity-90">Dine with us</p>
          <h1 className="font-primary text-4xl md:text-5xl mb-3">Restaurant &amp; bar</h1>
          <p className="max-w-2xl text-base md:text-lg opacity-90">
            Browse our menu, pre-order dishes for your table, and pay online — same flow as room bookings (test
            card).
          </p>
        </div>
      </div>

      <div className="container mx-auto max-w-7xl px-4 py-16 md:py-24">
        <div className="grid gap-12 lg:grid-cols-2 lg:gap-16 mb-16">
          <div>
            <h2 className="h3">Kitchen &amp; philosophy</h2>
            <p className="text-grey-600 text-justify leading-relaxed mb-4">
              We work with regional farms and small producers. Mornings start with viennoiserie and espresso;
              evenings move from small plates at the bar to a full tasting route or à la carte classics.
            </p>
            <p className="text-grey-600 text-justify leading-relaxed">
              Dietary requirements and children&apos;s menus are welcome — note preferences in your booking.
            </p>
          </div>
          <div className="rounded border border-grey-100 bg-grey-50 p-8">
            <h2 className="h3">Hours</h2>
            <ul className="space-y-3 text-grey-700 font-secondary">
              <li>
                <span className="font-semibold text-primary">Breakfast</span> — 6:30 – 11:00
              </li>
              <li>
                <span className="font-semibold text-primary">Lunch</span> — 12:00 – 15:00
              </li>
              <li>
                <span className="font-semibold text-primary">Dinner</span> — 18:00 – 22:30
              </li>
              <li>
                <span className="font-semibold text-primary">Bar &amp; lounge</span> — 11:00 – 01:00
              </li>
            </ul>
          </div>
        </div>

        <div className="grid gap-10 lg:grid-cols-[1fr_380px] lg:items-start">
          <div>
            <h2 className="h2 mb-6">Menu</h2>
            {menuLoading && <p className="text-grey-600">Loading menu…</p>}
            {menuErr && <p className="text-red-600 mb-4">{menuErr}</p>}
            {!menuLoading && !menuErr && categories.length === 0 && (
              <p className="text-grey-600">No dishes listed yet.</p>
            )}
            <div className="space-y-10">
              {categories.map((cat) => (
                <div key={cat.id}>
                  <h3 className="font-primary text-2xl text-primary mb-4 border-b border-grey-200 pb-2">
                    {cat.name}
                  </h3>
                  <ul className="space-y-4">
                    {cat.items.map((item) => {
                      const q = cart[item.id] ?? 0;
                      return (
                        <li
                          key={item.id}
                          className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border border-grey-100 bg-white p-4 shadow-sm"
                        >
                          <div className="min-w-0">
                            <p className="font-semibold text-lg">{item.name}</p>
                            {item.description && (
                              <p className="text-sm text-grey-600 mt-1 leading-relaxed">{item.description}</p>
                            )}
                            <p className="text-primary font-medium mt-2">
                              {formatMoney(Number(item.price), item.currency)}
                            </p>
                          </div>
                          <div className="flex items-center gap-2 shrink-0">
                            <button
                              type="button"
                              className="btn btn-sm btn-secondary w-10"
                              aria-label="Decrease"
                              onClick={() => setQty(item.id, q - 1)}
                            >
                              −
                            </button>
                            <span className="w-8 text-center font-mono">{q}</span>
                            <button
                              type="button"
                              className="btn btn-sm btn-secondary w-10"
                              aria-label="Increase"
                              onClick={() => setQty(item.id, q + 1)}
                            >
                              +
                            </button>
                          </div>
                        </li>
                      );
                    })}
                  </ul>
                </div>
              ))}
            </div>
          </div>

          <aside className="lg:sticky lg:top-28 rounded border border-grey-100 bg-white p-6 shadow-lg">
            <h2 className="h3 mb-4">Book a table</h2>
            {!token && (
              <p className="text-sm text-grey-600 mb-4">
                <Link to="/login" className="text-accent underline" state={{ from: '/restaurant' }}>
                  Sign in
                </Link>{' '}
                to reserve and pay.
              </p>
            )}
            <form onSubmit={onSubmit} className="space-y-4">
              {submitErr && <p className="text-sm text-red-600">{submitErr}</p>}
              <div>
                <label className="block text-sm font-medium mb-1" htmlFor="rb-date">
                  Date
                </label>
                <input
                  id="rb-date"
                  type="date"
                  required
                  className="w-full border border-grey-200 px-3 py-2"
                  value={bookingDate}
                  onChange={(e) => setBookingDate(e.target.value)}
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1" htmlFor="rb-time">
                  Time (24h)
                </label>
                <input
                  id="rb-time"
                  type="time"
                  required
                  className="w-full border border-grey-200 px-3 py-2"
                  value={bookingTime}
                  onChange={(e) => setBookingTime(e.target.value)}
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1" htmlFor="rb-party">
                  Party size
                </label>
                <input
                  id="rb-party"
                  type="number"
                  min={1}
                  max={20}
                  required
                  className="w-full border border-grey-200 px-3 py-2"
                  value={partySize}
                  onChange={(e) => setPartySize(Number(e.target.value))}
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1" htmlFor="rb-notes">
                  Notes (optional)
                </label>
                <textarea
                  id="rb-notes"
                  rows={3}
                  maxLength={2000}
                  className="w-full border border-grey-200 px-3 py-2 text-sm"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Allergies, occasion, preferred table…"
                />
              </div>
              <div className="border-t border-grey-100 pt-4">
                <p className="text-sm text-grey-600 mb-1">Pre-order total</p>
                <p className="font-primary text-2xl text-primary">
                  {cartLines.length === 0 ? '—' : formatMoney(cartTotal.sum, cartTotal.currency)}
                </p>
                <p className="text-xs text-grey-500 mt-2">
                  You will confirm payment on the next step (demo test card).
                </p>
              </div>
              <button type="submit" className="btn btn-primary w-full" disabled={submitting}>
                {submitting ? 'Creating booking…' : token ? 'Continue to payment' : 'Sign in to continue'}
              </button>
            </form>
          </aside>
        </div>

        <div className="mt-16 flex flex-col sm:flex-row gap-4 justify-center items-center">
          <Link to="/#rooms" className="btn btn-primary btn-lg max-w-xs w-full sm:w-auto text-center">
            Book a stay
          </Link>
          <Link to="/my-bookings" className="btn btn-secondary btn-lg max-w-xs w-full sm:w-auto text-center">
            My bookings
          </Link>
        </div>
      </div>
    </section>
  );
}
