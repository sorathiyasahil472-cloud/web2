import { useState } from 'react';
import { validateEmail } from '../utils/validators';
import { useCart } from '../hooks/useCart';

export default function Newsletter() {
  const [email, setEmail] = useState('');
  const [error, setError] = useState('');
  const [subscribed, setSubscribed] = useState(false);
  const { showToast } = useCart();

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!validateEmail(email)) {
      setError('Please enter a valid email address.');
      return;
    }
    setError('');
    setSubscribed(true);
    setEmail('');
    showToast('Welcome to The Drip Vault Private Dispatch');
  };

  return (
    <section className="newsletter" aria-label="Newsletter signup">
      <div className="container newsletter__inner">
        <div>
          <span className="eyebrow">Private Dispatch</span>
          <h2 className="newsletter__title">Early Access to Vault Drops</h2>
          <p className="newsletter__copy">
            Receive curated release alerts from Amiri, Chrome Hearts, Rolex, and
            limited archive arrivals before public listing.
          </p>
        </div>

        <div>
          <form className="newsletter__form" onSubmit={handleSubmit} noValidate>
            <label htmlFor="newsletter-email" className="sr-only">
              Email address
            </label>
            <input
              id="newsletter-email"
              type="email"
              className="newsletter__input"
              placeholder="Enter your email address"
              value={email}
              onChange={(e) => {
                setEmail(e.target.value);
                setError('');
              }}
            />
            <button type="submit" className="btn btn--primary">
              Subscribe
            </button>
          </form>
          {error && <p className="form-error" style={{ marginTop: '0.5rem' }}>{error}</p>}
          {subscribed && !error && (
            <p style={{ marginTop: '0.5rem', fontSize: '0.8125rem', color: 'var(--color-success)' }}>
              You are subscribed to THE DRIP VAULT private list.
            </p>
          )}
        </div>
      </div>
    </section>
  );
}
