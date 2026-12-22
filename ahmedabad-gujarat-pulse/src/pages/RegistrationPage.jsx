import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { GUJARAT_CITIES } from '../data/navigation';
import { useAuth } from '../context/AuthContext';
import { extractApiError } from '../services/apiClient';

export default function RegistrationPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    name: '',
    email: '',
    city: 'Ahmedabad',
    password: '',
  });
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.name.trim() || !form.email.includes('@') || form.password.length < 6) {
      setError('Enter your name, a valid email, and a password of at least 6 characters.');
      return;
    }
    setSubmitting(true);
    setError('');
    try {
      await register({
        name: form.name.trim(),
        email: form.email.trim(),
        city: form.city,
        password: form.password,
      });
      navigate('/profile');
    } catch (err) {
      setError(extractApiError(err, 'Unable to create account.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-md px-4 py-14 sm:px-6">
      <div className="border-t-4 border-pulse-red bg-white p-6 shadow-sm ring-1 ring-gray-200 sm:p-8">
        <p className="text-[11px] font-bold uppercase tracking-[0.16em] text-pulse-red">
          Reader Membership
        </p>
        <h1 className="mt-1 font-editorial text-3xl font-bold text-gray-950">
          Create Your Pulse Account
        </h1>
        <p className="mt-2 text-xs text-gray-600">
          Personalize your city bureau, bookmark stories, and stay updated
          across Gujarat.
        </p>

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label
              htmlFor="reg-name"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Full Name
            </label>
            <input
              id="reg-name"
              type="text"
              value={form.name}
              onChange={(e) => {
                setForm({ ...form, name: e.target.value });
                setError('');
              }}
              placeholder="Aarav Patel"
              className="mt-1.5 w-full border border-gray-300 px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            />
          </div>

          <div>
            <label
              htmlFor="reg-email"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Email Address
            </label>
            <input
              id="reg-email"
              type="email"
              value={form.email}
              onChange={(e) => {
                setForm({ ...form, email: e.target.value });
                setError('');
              }}
              placeholder="aarav@example.com"
              className="mt-1.5 w-full border border-gray-300 px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            />
          </div>

          <div>
            <label
              htmlFor="reg-city"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Home City / Bureau
            </label>
            <select
              id="reg-city"
              value={form.city}
              onChange={(e) => setForm({ ...form, city: e.target.value })}
              className="mt-1.5 w-full border border-gray-300 bg-white px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            >
              {GUJARAT_CITIES.map((city) => (
                <option key={city} value={city}>
                  {city}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label
              htmlFor="reg-password"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Password
            </label>
            <input
              id="reg-password"
              type="password"
              value={form.password}
              onChange={(e) => {
                setForm({ ...form, password: e.target.value });
                setError('');
              }}
              placeholder="Minimum 6 characters"
              className="mt-1.5 w-full border border-gray-300 px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            />
          </div>

          {error && <p className="text-xs font-medium text-pulse-red">{error}</p>}

          <button
            type="submit"
            disabled={submitting}
            className="w-full bg-pulse-red py-2.5 text-xs font-bold uppercase tracking-wider text-white transition-colors hover:bg-pulse-redDark disabled:opacity-60"
          >
            {submitting ? 'Creating Account...' : 'Create Account'}
          </button>
        </form>

        <p className="mt-6 border-t border-gray-200 pt-4 text-center text-xs text-gray-600">
          Already registered?{' '}
          <Link to="/login" className="font-bold text-gray-950 hover:underline">
            Log in here
          </Link>
        </p>
      </div>
    </div>
  );
}
