import { useState } from 'react';
import { Link } from 'react-router-dom';
import { authService } from '../services/authService';
import { extractApiError } from '../services/apiClient';
import { validateEmail } from '../utils/validators';

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [error, setError] = useState('');
  const [sent, setSent] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validateEmail(email)) {
      setError('Please enter a valid email address.');
      return;
    }
    setError('');
    setLoading(true);
    try {
      await authService.forgotPassword(email);
      setSent(true);
    } catch (err) {
      setError(extractApiError(err, 'Unable to initiate password recovery.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="section">
      <div className="container">
        <div className="auth-wrapper">
          <span className="eyebrow">Account Recovery</span>
          <h1 className="display-title" style={{ fontSize: '2.15rem', marginBlock: '0.45rem 0.85rem' }}>
            Reset Password
          </h1>
          <p style={{ fontSize: '0.875rem', color: 'var(--color-ink-secondary)', marginBottom: '1.5rem' }}>
            Enter the email address associated with your Vault account to
            receive password reset instructions.
          </p>

          {sent ? (
            <div style={{ padding: '1.25rem', backgroundColor: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
              <p style={{ fontSize: '0.875rem', marginBottom: '1rem' }}>
                If an account exists for <strong>{email}</strong>, a recovery
                link has been dispatched.
              </p>
              <Link to="/login" className="btn btn--primary btn--full">
                Return to Sign In
              </Link>
            </div>
          ) : (
            <form
              onSubmit={handleSubmit}
              style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}
              noValidate
            >
              <div className="form-field">
                <label className="form-label" htmlFor="reset-email">
                  Email Address
                </label>
                <input
                  id="reset-email"
                  type="email"
                  className={`form-input ${error ? 'form-input--error' : ''}`}
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="client@thedripvault.com"
                />
                {error && <span className="form-error">{error}</span>}
              </div>

              <button type="submit" className="btn btn--primary btn--full" disabled={loading}>
                {loading ? 'Dispatching...' : 'Send Recovery Link'}
              </button>

              <Link
                to="/login"
                style={{ fontSize: '0.8125rem', textAlign: 'center', textDecoration: 'underline' }}
              >
                Back to Sign In
              </Link>
            </form>
          )}
        </div>
      </div>
    </section>
  );
}
