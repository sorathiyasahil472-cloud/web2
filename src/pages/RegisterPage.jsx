import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useCart } from '../hooks/useCart';
import { extractApiError } from '../services/apiClient';
import {
  validateEmail,
  validateMinLength,
  validateRequired,
} from '../utils/validators';

export default function RegisterPage() {
  const { register } = useAuth();
  const { showToast } = useCart();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: '',
    email: '',
    phone: '',
    password: '',
    confirmPassword: '',
  });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const next = {};
    if (!validateRequired(form.name)) next.name = 'Full name is required.';
    if (!validateEmail(form.email)) next.email = 'Valid email is required.';
    if (!validateMinLength(form.password, 6))
      next.password = 'Password must be at least 6 characters.';
    if (form.password !== form.confirmPassword)
      next.confirmPassword = 'Passwords do not match.';

    setErrors(next);
    if (Object.keys(next).length > 0) return;

    setLoading(true);
    try {
      await register(form);
      showToast('Vault membership created');
      navigate('/account', { replace: true });
    } catch (err) {
      setErrors({ submit: extractApiError(err, 'Unable to register account.') });
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="section">
      <div className="container">
        <div className="auth-wrapper">
          <span className="eyebrow">Private Client Registration</span>
          <h1 className="display-title" style={{ fontSize: '2.15rem', marginBlock: '0.45rem 1.25rem' }}>
            Create Account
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
              <label className="form-label" htmlFor="reg-name">Full Name</label>
              <input
                id="reg-name"
                className={`form-input ${errors.name ? 'form-input--error' : ''}`}
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
              {errors.name && <span className="form-error">{errors.name}</span>}
            </div>

            <div className="form-field">
              <label className="form-label" htmlFor="reg-email">Email Address</label>
              <input
                id="reg-email"
                type="email"
                className={`form-input ${errors.email ? 'form-input--error' : ''}`}
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
              {errors.email && <span className="form-error">{errors.email}</span>}
            </div>

            <div className="form-field">
              <label className="form-label" htmlFor="reg-phone">Phone (Optional)</label>
              <input
                id="reg-phone"
                className="form-input"
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
              />
            </div>

            <div className="form-field">
              <label className="form-label" htmlFor="reg-pass">Password</label>
              <input
                id="reg-pass"
                type="password"
                className={`form-input ${errors.password ? 'form-input--error' : ''}`}
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
              />
              {errors.password && <span className="form-error">{errors.password}</span>}
            </div>

            <div className="form-field">
              <label className="form-label" htmlFor="reg-confirm">Confirm Password</label>
              <input
                id="reg-confirm"
                type="password"
                className={`form-input ${errors.confirmPassword ? 'form-input--error' : ''}`}
                value={form.confirmPassword}
                onChange={(e) =>
                  setForm({ ...form, confirmPassword: e.target.value })
                }
              />
              {errors.confirmPassword && (
                <span className="form-error">{errors.confirmPassword}</span>
              )}
            </div>

            <button
              type="submit"
              className="btn btn--primary btn--full"
              disabled={loading}
            >
              {loading ? 'Creating Membership...' : 'Register'}
            </button>
          </form>

          <p style={{ marginTop: '1.5rem', fontSize: '0.8125rem', color: 'var(--color-ink-secondary)', textAlign: 'center' }}>
            Already a Vault member?{' '}
            <Link to="/login" style={{ fontWeight: 600, textDecoration: 'underline', color: 'var(--color-ink)' }}>
              Sign In
            </Link>
          </p>
        </div>
      </div>
    </section>
  );
}
