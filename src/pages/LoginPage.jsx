import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useCart } from '../hooks/useCart';
import { extractApiError } from '../services/apiClient';
import { validateEmail, validateMinLength } from '../utils/validators';

export default function LoginPage() {
  const { login } = useAuth();
  const { showToast } = useCart();
  const navigate = useNavigate();
  const location = useLocation();
  const redirectTo = location.state?.from || '/account';

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const nextErrors = {};
    if (!validateEmail(email)) nextErrors.email = 'Enter a valid email address.';
    if (!validateMinLength(password, 6))
      nextErrors.password = 'Password must be at least 6 characters.';
    setErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) return;

    setLoading(true);
    try {
      await login({ email, password });
      showToast('Signed in to THE DRIP VAULT');
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setErrors({ submit: extractApiError(err, 'Invalid email or password.') });
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="section">
      <div className="container">
        <div className="auth-wrapper">
          <span className="eyebrow">Vault Member Access</span>
          <h1 className="display-title" style={{ fontSize: '2.15rem', marginBlock: '0.45rem 1.25rem' }}>
            Sign In
          </h1>

          <form
            onSubmit={handleSubmit}
            style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}
            noValidate
          >
            {errors.submit && (
              <div className="form-error" role="alert">
                {errors.submit}
              </div>
            )}

            <div className="form-field">
              <label className="form-label" htmlFor="login-email">
                Email Address
              </label>
              <input
                id="login-email"
                type="email"
                className={`form-input ${errors.email ? 'form-input--error' : ''}`}
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="client@thedripvault.com"
              />
              {errors.email && <span className="form-error">{errors.email}</span>}
            </div>

            <div className="form-field">
              <label className="form-label" htmlFor="login-password">
                Password
              </label>
              <input
                id="login-password"
                type="password"
                className={`form-input ${errors.password ? 'form-input--error' : ''}`}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
              />
              {errors.password && (
                <span className="form-error">{errors.password}</span>
              )}
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
              <Link
                to="/forgot-password"
                style={{ fontSize: '0.75rem', textDecoration: 'underline' }}
              >
                Forgot password?
              </Link>
            </div>

            <button
              type="submit"
              className="btn btn--primary btn--full"
              disabled={loading}
            >
              {loading ? 'Signing In...' : 'Sign In'}
            </button>
          </form>

          <p style={{ marginTop: '1.5rem', fontSize: '0.8125rem', color: 'var(--color-ink-secondary)', textAlign: 'center' }}>
            New to THE DRIP VAULT?{' '}
            <Link to="/register" style={{ fontWeight: 600, textDecoration: 'underline', color: 'var(--color-ink)' }}>
              Create an Account
            </Link>
          </p>
        </div>
      </div>
    </section>
  );
}
