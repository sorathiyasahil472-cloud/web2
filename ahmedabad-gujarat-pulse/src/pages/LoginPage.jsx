import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { extractApiError } from '../services/apiClient';

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email.trim() || !password.trim()) {
      setError('Please enter both your email address and password.');
      return;
    }
    setSubmitting(true);
    setError('');
    try {
      await login({ email: email.trim(), password });
      navigate('/profile');
    } catch (err) {
      setError(extractApiError(err, 'Invalid email or password.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-md px-4 py-14 sm:px-6">
      <div className="border-t-4 border-gray-950 bg-white p-6 shadow-sm ring-1 ring-gray-200 sm:p-8">
        <p className="text-[11px] font-bold uppercase tracking-[0.16em] text-pulse-red">
          Subscriber Access
        </p>
        <h1 className="mt-1 font-editorial text-3xl font-bold text-gray-950">
          Log in to Pulse
        </h1>
        <p className="mt-2 text-xs text-gray-600">
          Access your saved stories, city desk preferences, and morning
          briefings.
        </p>

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label
              htmlFor="login-email"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Email Address
            </label>
            <input
              id="login-email"
              type="email"
              value={email}
              onChange={(e) => {
                setEmail(e.target.value);
                setError('');
              }}
              placeholder="you@example.com"
              className="mt-1.5 w-full border border-gray-300 px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            />
          </div>

          <div>
            <label
              htmlFor="login-password"
              className="block text-xs font-bold uppercase tracking-wider text-gray-700"
            >
              Password
            </label>
            <input
              id="login-password"
              type="password"
              value={password}
              onChange={(e) => {
                setPassword(e.target.value);
                setError('');
              }}
              placeholder="Enter password"
              className="mt-1.5 w-full border border-gray-300 px-3 py-2 text-sm focus:border-gray-900 focus:outline-none"
            />
          </div>

          {error && <p className="text-xs font-medium text-pulse-red">{error}</p>}

          <button
            type="submit"
            disabled={submitting}
            className="w-full bg-gray-950 py-2.5 text-xs font-bold uppercase tracking-wider text-white transition-colors hover:bg-pulse-red disabled:opacity-60"
          >
            {submitting ? 'Signing In...' : 'Log In'}
          </button>
        </form>

        <p className="mt-6 border-t border-gray-200 pt-4 text-center text-xs text-gray-600">
          New to Ahmedabad &amp; Gujarat Pulse?{' '}
          <Link to="/register" className="font-bold text-pulse-red hover:underline">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  );
}
