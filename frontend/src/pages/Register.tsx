import { useState, type FormEvent } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { ScrollToTop } from '@/components';
import { useAuth } from '@/context/AuthContext';

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const from = (location.state as { from?: string } | null)?.from || '/';
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [phone, setPhone] = useState('');
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setErr(null);
    setBusy(true);
    try {
      await register(email.trim(), password, fullName.trim(), phone.trim() || undefined);
      navigate(from, { replace: true });
    } catch (ex) {
      setErr(ex instanceof Error ? ex.message : 'Registration failed');
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="pt-28 pb-24 min-h-screen bg-grey-50">
      <ScrollToTop />
      <div className="container mx-auto max-w-md px-4">
        <h1 className="h2 text-center mb-8">Create account</h1>
        <form onSubmit={onSubmit} className="bg-white shadow-lg p-8 space-y-4">
          {err && <p className="text-sm text-red-600">{err}</p>}
          <div>
            <label className="block text-sm font-medium mb-1" htmlFor="fn">
              Full name
            </label>
            <input
              id="fn"
              required
              className="w-full border border-grey-200 px-3 py-2"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1" htmlFor="email">
              Email
            </label>
            <input
              id="email"
              type="email"
              required
              className="w-full border border-grey-200 px-3 py-2"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1" htmlFor="phone">
              Phone (optional)
            </label>
            <input
              id="phone"
              className="w-full border border-grey-200 px-3 py-2"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1" htmlFor="pw">
              Password (min 6)
            </label>
            <input
              id="pw"
              type="password"
              minLength={6}
              required
              className="w-full border border-grey-200 px-3 py-2"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>
          <button type="submit" className="btn btn-primary w-full" disabled={busy}>
            {busy ? 'Creating…' : 'Register'}
          </button>
          <p className="text-center text-sm text-grey-600">
            Already have an account?{' '}
            <Link to="/login" state={{ from }} className="text-accent underline">
              Sign in
            </Link>
          </p>
        </form>
      </div>
    </section>
  );
}
