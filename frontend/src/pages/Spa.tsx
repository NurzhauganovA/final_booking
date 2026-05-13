import { useCallback, useEffect, useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ScrollToTop } from '@/components';
import { createSpaBooking, fetchSpaTreatments } from '@/api/spa';
import type { SpaTreatmentDTO } from '@/api/spa';
import { useAuth } from '@/context/AuthContext';
import { formatMoney } from '@/lib/formatMoney';

const HERO =
  'https://images.unsplash.com/photo-1544161515-4ab6ce6db874?auto=format&fit=crop&w=1600&q=80';

/** Default slot: tomorrow 11:00 local, for datetime-local */
function defaultSlotLocal(): string {
  const d = new Date();
  d.setDate(d.getDate() + 1);
  d.setHours(11, 0, 0, 0);
  const pad = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

export default function Spa() {
  const { token } = useAuth();
  const navigate = useNavigate();
  const [treatments, setTreatments] = useState<SpaTreatmentDTO[]>([]);
  const [loadErr, setLoadErr] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [treatmentId, setTreatmentId] = useState<number | null>(null);
  const [startLocal, setStartLocal] = useState(defaultSlotLocal);
  const [notes, setNotes] = useState('');
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setLoadErr(null);
    try {
      const data = await fetchSpaTreatments();
      setTreatments(data);
      setTreatmentId((prev) => (prev !== null ? prev : data[0]?.id ?? null));
    } catch (e) {
      setLoadErr(e instanceof Error ? e.message : 'Could not load treatments');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const selected = treatments.find((t) => t.id === treatmentId) ?? null;

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setSubmitErr(null);
    if (!token) {
      navigate('/login', { state: { from: '/spa' } });
      return;
    }
    if (!treatmentId) {
      setSubmitErr('Choose a treatment.');
      return;
    }
    const startAt = new Date(startLocal);
    if (Number.isNaN(startAt.getTime())) {
      setSubmitErr('Invalid date and time.');
      return;
    }
    setSubmitting(true);
    try {
      const booking = await createSpaBooking(
        {
          treatment_id: treatmentId,
          start_at: startAt.toISOString(),
          notes: notes.trim() || null,
        },
        token,
      );
      navigate(`/pay/spa/${booking.id}`, { replace: true });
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
          <p className="font-tertiary uppercase tracking-[6px] text-sm mb-2 opacity-90">Wellness</p>
          <h1 className="font-primary text-4xl md:text-5xl mb-3">Spa &amp; fitness</h1>
          <p className="max-w-2xl text-base md:text-lg opacity-90">
            Pick a treatment, choose a time, and pay online with the same demo checkout as hotel stays.
          </p>
        </div>
      </div>

      <div className="container mx-auto max-w-7xl px-4 py-16 md:py-24">
        <div className="grid gap-10 md:grid-cols-3 mb-16">
          <article className="border border-grey-100 p-6 shadow-sm">
            <h2 className="h3">Thermal &amp; wet area</h2>
            <p className="mt-4 text-grey-600 text-sm leading-relaxed">
              Finnish sauna, steam room, ice plunge, and heated relaxation loungers. Robes and slippers are
              provided; age 16+ in wet zones unless accompanied.
            </p>
          </article>
          <article className="border border-grey-100 p-6 shadow-sm">
            <h2 className="h3">Movement</h2>
            <p className="mt-4 text-grey-600 text-sm leading-relaxed">
              Yoga and mobility classes (schedule at reception). Cardio and light weights in the fitness corner —
              24h for hotel guests with key card.
            </p>
          </article>
          <article className="border border-grey-100 p-6 shadow-sm">
            <h2 className="h3">How booking works</h2>
            <p className="mt-4 text-grey-600 text-sm leading-relaxed">
              Your slot stays <strong>pending</strong> until you complete test payment. You can cancel from
              &ldquo;My bookings&rdquo; while allowed by status.
            </p>
          </article>
        </div>

        <div className="grid gap-10 lg:grid-cols-[1fr_400px] lg:items-start">
          <div>
            <h2 className="h2 mb-6">Treatments &amp; prices</h2>
            {loading && <p className="text-grey-600">Loading…</p>}
            {loadErr && <p className="text-red-600">{loadErr}</p>}
            {!loading && !loadErr && treatments.length === 0 && (
              <p className="text-grey-600">No treatments available.</p>
            )}
            <ul className="space-y-4">
              {treatments.map((t) => (
                <li key={t.id}>
                  <label className="flex gap-4 cursor-pointer border border-grey-100 bg-white p-5 shadow-sm hover:border-accent/40 has-[:checked]:border-accent has-[:checked]:ring-1 has-[:checked]:ring-accent/30">
                    <input
                      type="radio"
                      name="treatment"
                      className="mt-1"
                      checked={treatmentId === t.id}
                      onChange={() => setTreatmentId(t.id)}
                    />
                    <div className="min-w-0 flex-1">
                      <p className="font-semibold text-lg">{t.name}</p>
                      <p className="text-sm text-grey-600 mt-1 leading-relaxed">{t.description}</p>
                      <p className="text-sm text-grey-500 mt-2">{t.duration_minutes} minutes</p>
                      <p className="text-primary font-medium mt-2">
                        {formatMoney(Number(t.price), t.currency)}
                      </p>
                    </div>
                  </label>
                </li>
              ))}
            </ul>
          </div>

          <aside className="lg:sticky lg:top-28 rounded border border-grey-100 bg-white p-6 shadow-lg">
            <h2 className="h3 mb-4">Book a treatment</h2>
            {!token && (
              <p className="text-sm text-grey-600 mb-4">
                <Link to="/login" className="text-accent underline" state={{ from: '/spa' }}>
                  Sign in
                </Link>{' '}
                to reserve and pay.
              </p>
            )}
            <form onSubmit={onSubmit} className="space-y-4">
              {submitErr && <p className="text-sm text-red-600">{submitErr}</p>}
              <div>
                <label className="block text-sm font-medium mb-1" htmlFor="spa-start">
                  Date &amp; time
                </label>
                <input
                  id="spa-start"
                  type="datetime-local"
                  required
                  className="w-full border border-grey-200 px-3 py-2"
                  value={startLocal}
                  onChange={(e) => setStartLocal(e.target.value)}
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1" htmlFor="spa-notes">
                  Notes (optional)
                </label>
                <textarea
                  id="spa-notes"
                  rows={3}
                  maxLength={2000}
                  className="w-full border border-grey-200 px-3 py-2 text-sm"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Pressure preference, health notes…"
                />
              </div>
              {selected && (
                <div className="border-t border-grey-100 pt-4">
                  <p className="text-sm text-grey-600 mb-1">Selected</p>
                  <p className="font-semibold">{selected.name}</p>
                  <p className="font-primary text-2xl text-primary mt-2">
                    {formatMoney(Number(selected.price), selected.currency)}
                  </p>
                </div>
              )}
              <button type="submit" className="btn btn-primary w-full" disabled={submitting || !treatments.length}>
                {submitting ? 'Booking…' : token ? 'Continue to payment' : 'Sign in to continue'}
              </button>
            </form>
          </aside>
        </div>

        <div className="mt-14 flex flex-col sm:flex-row gap-3 justify-center">
          <Link to="/#rooms" className="btn btn-primary btn-sm max-w-xs mx-auto w-full sm:w-auto">
            Browse rooms
          </Link>
          <Link to="/my-bookings" className="btn btn-secondary btn-sm max-w-xs mx-auto w-full sm:w-auto">
            My bookings
          </Link>
        </div>
      </div>
    </section>
  );
}
