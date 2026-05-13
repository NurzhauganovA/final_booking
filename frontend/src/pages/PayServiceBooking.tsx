import { useEffect, useState, type FormEvent } from 'react';
import { Link, Navigate, useLocation, useNavigate, useParams } from 'react-router-dom';
import { ScrollToTop } from '@/components';
import { fetchRestaurantCheckout, postRestaurantTestPayment } from '@/api/restaurant';
import { fetchSpaCheckout, postSpaTestPayment } from '@/api/spa';
import type { ServiceCheckoutDTO } from '@/api/restaurant';
import { useAuth } from '@/context/AuthContext';
import { formatMoney } from '@/lib/formatMoney';

export default function PayServiceBooking() {
  const { bookingId } = useParams<{ bookingId: string }>();
  const id = Number(bookingId);
  const location = useLocation();
  const kind: 'restaurant' | 'spa' = location.pathname.startsWith('/pay/spa/') ? 'spa' : 'restaurant';
  const { token, loading: authLoading } = useAuth();
  const navigate = useNavigate();

  const [info, setInfo] = useState<ServiceCheckoutDTO | null>(null);
  const [loadErr, setLoadErr] = useState<string | null>(null);
  const [payErr, setPayErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const [cardNumber, setCardNumber] = useState('4242424242424242');
  const [cardholderName, setCardholderName] = useState('');
  const [expMonth, setExpMonth] = useState(12);
  const [expYear, setExpYear] = useState(2030);

  useEffect(() => {
    if (!Number.isFinite(id) || id <= 0 || !token) return;
    let cancelled = false;
    (async () => {
      setLoadErr(null);
      try {
        const data =
          kind === 'spa' ? await fetchSpaCheckout(id, token) : await fetchRestaurantCheckout(id, token);
        if (!cancelled) setInfo(data);
      } catch (e) {
        if (!cancelled) setLoadErr(e instanceof Error ? e.message : 'Failed to load checkout');
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [id, token, kind]);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!token) return;
    setPayErr(null);
    setBusy(true);
    try {
      const payload = {
        card_number: cardNumber.replace(/\s/g, ''),
        cardholder_name: cardholderName.trim(),
        exp_month: expMonth,
        exp_year: expYear,
      };
      if (kind === 'spa') {
        await postSpaTestPayment(id, payload, token);
      } else {
        await postRestaurantTestPayment(id, payload, token);
      }
      navigate('/my-bookings', { replace: true });
    } catch (ex) {
      setPayErr(ex instanceof Error ? ex.message : 'Payment failed');
    } finally {
      setBusy(false);
    }
  };

  const payPath = kind === 'spa' ? `/pay/spa/${id}` : `/pay/restaurant/${id}`;

  if (!Number.isFinite(id) || id <= 0) {
    return (
      <section className="pt-28 container mx-auto px-4">
        <p>Invalid payment link.</p>
      </section>
    );
  }

  if (authLoading) {
    return (
      <section className="pt-28 pb-24 min-h-screen bg-grey-50">
        <ScrollToTop />
        <div className="container mx-auto max-w-lg px-4 text-center">
          <p>Loading…</p>
        </div>
      </section>
    );
  }

  if (!token) {
    return <Navigate to="/login" replace state={{ from: payPath }} />;
  }

  if (loadErr) {
    return (
      <section className="pt-28 pb-24 min-h-screen bg-grey-50">
        <ScrollToTop />
        <div className="container mx-auto max-w-lg px-4 text-center">
          <p className="text-red-600 mb-4">{loadErr}</p>
          <Link to="/my-bookings" className="text-accent underline">
            My bookings
          </Link>
        </div>
      </section>
    );
  }

  if (!info) {
    return (
      <section className="pt-28 pb-24 min-h-screen bg-grey-50">
        <ScrollToTop />
        <div className="container mx-auto max-w-lg px-4 text-center">
          <p>Loading checkout…</p>
        </div>
      </section>
    );
  }

  if (info.status !== 'pending') {
    return (
      <section className="pt-28 pb-24 min-h-screen bg-grey-50">
        <ScrollToTop />
        <div className="container mx-auto max-w-lg px-4 text-center space-y-4">
          <h1 className="h2">No payment due</h1>
          <p className="text-grey-600">
            This reservation is already <strong>{info.status}</strong>. Nothing to pay here.
          </p>
          <Link to="/my-bookings" className="btn btn-primary inline-block">
            Back to my bookings
          </Link>
        </div>
      </section>
    );
  }

  const amountLabel = formatMoney(Number(info.amount), info.currency);
  const heading = kind === 'spa' ? 'Pay for your spa treatment' : 'Pay for your table';

  return (
    <section className="pt-28 pb-24 min-h-screen bg-grey-50">
      <ScrollToTop />
      <div className="container mx-auto max-w-lg px-4">
        <p className="font-tertiary uppercase tracking-[4px] text-sm text-grey-500 mb-1">Test checkout</p>
        <h1 className="h2 mb-2">{heading}</h1>
        <p className="text-grey-600 mb-2">{info.title}</p>
        <p className="text-sm text-grey-500 mb-6">{info.subtitle}</p>

        <div className="bg-white shadow-lg p-8 mb-6">
          <p className="text-sm text-grey-600 mb-1">Total due</p>
          <p className="font-primary text-3xl text-primary mb-6">{amountLabel}</p>

          <div className="rounded border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-950 mb-6">
            <strong>Demo only:</strong> full card numbers are not stored (PCI). We save a mask, BIN, last 4 digits,
            expiry, and name. Success: <code className="text-xs">4242 4242 4242 4242</code>. Decline:{' '}
            <code className="text-xs">4000 0000 0000 0002</code>.
          </div>

          <form onSubmit={onSubmit} className="space-y-4">
            {payErr && <p className="text-sm text-red-600">{payErr}</p>}
            <div>
              <label className="block text-sm font-medium mb-1" htmlFor="svc-cc">
                Card number
              </label>
              <input
                id="svc-cc"
                inputMode="numeric"
                autoComplete="cc-number"
                className="w-full border border-grey-200 px-3 py-2 font-mono tracking-wide"
                value={cardNumber}
                onChange={(e) => setCardNumber(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1" htmlFor="svc-nm">
                Name on card
              </label>
              <input
                id="svc-nm"
                autoComplete="cc-name"
                required
                className="w-full border border-grey-200 px-3 py-2"
                value={cardholderName}
                onChange={(e) => setCardholderName(e.target.value)}
                placeholder="As printed on card"
              />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-1" htmlFor="svc-em">
                  Exp. month
                </label>
                <input
                  id="svc-em"
                  type="number"
                  min={1}
                  max={12}
                  required
                  className="w-full border border-grey-200 px-3 py-2"
                  value={expMonth}
                  onChange={(e) => setExpMonth(Number(e.target.value))}
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1" htmlFor="svc-ey">
                  Exp. year
                </label>
                <input
                  id="svc-ey"
                  type="number"
                  min={2024}
                  max={2100}
                  required
                  className="w-full border border-grey-200 px-3 py-2"
                  value={expYear}
                  onChange={(e) => setExpYear(Number(e.target.value))}
                />
              </div>
            </div>
            <button type="submit" className="btn btn-primary w-full" disabled={busy}>
              {busy ? 'Processing…' : `Pay ${amountLabel}`}
            </button>
          </form>
        </div>

        <p className="text-center text-sm">
          <Link to="/my-bookings" className="text-accent underline">
            Cancel and return to bookings
          </Link>
        </p>
      </div>
    </section>
  );
}
