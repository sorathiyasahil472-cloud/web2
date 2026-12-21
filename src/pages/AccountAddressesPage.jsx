import { useState } from 'react';
import { Trash2 } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { useCart } from '../hooks/useCart';
import {
  validatePhone,
  validatePostalCode,
  validateRequired,
} from '../utils/validators';

export default function AccountAddressesPage() {
  const { addresses, addAddress, deleteAddress, setDefaultAddress } = useAuth();
  const { showToast } = useCart();
  const [showForm, setShowForm] = useState(false);
  const [errors, setErrors] = useState({});
  const [form, setForm] = useState({
    label: 'Residence',
    fullName: '',
    phone: '',
    line1: '',
    city: '',
    state: '',
    postalCode: '',
    country: 'United States',
    isDefault: false,
  });

  const handleCreate = (e) => {
    e.preventDefault();
    const next = {};
    if (!validateRequired(form.fullName)) next.fullName = 'Required';
    if (!validatePhone(form.phone)) next.phone = 'Valid phone required';
    if (!validateRequired(form.line1)) next.line1 = 'Required';
    if (!validateRequired(form.city)) next.city = 'Required';
    if (!validatePostalCode(form.postalCode)) next.postalCode = 'Valid code required';
    setErrors(next);
    if (Object.keys(next).length > 0) return;

    addAddress(form);
    setShowForm(false);
    setForm({
      label: 'Residence',
      fullName: '',
      phone: '',
      line1: '',
      city: '',
      state: '',
      postalCode: '',
      country: 'United States',
      isDefault: false,
    });
    showToast('Address saved');
  };

  return (
    <div className="account-card">
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: '1rem',
          marginBottom: '1.5rem',
        }}
      >
        <div>
          <span className="eyebrow">Dispatch Book</span>
          <h2 className="display-title" style={{ fontSize: '1.85rem', marginTop: '0.25rem' }}>
            Saved Addresses
          </h2>
        </div>
        <button
          type="button"
          className="btn btn--primary btn--sm"
          onClick={() => setShowForm((prev) => !prev)}
        >
          {showForm ? 'Cancel' : 'Add New Address'}
        </button>
      </div>

      {showForm && (
        <form
          onSubmit={handleCreate}
          style={{
            border: '1px solid var(--color-border)',
            padding: '1.25rem',
            marginBottom: '1.5rem',
            backgroundColor: 'var(--color-surface)',
          }}
          noValidate
        >
          <div className="form-grid-2">
            <div className="form-field">
              <label className="form-label" htmlFor="addr-label">Label</label>
              <input
                id="addr-label"
                className="form-input"
                value={form.label}
                onChange={(e) => setForm({ ...form, label: e.target.value })}
              />
            </div>
            <div className="form-field">
              <label className="form-label" htmlFor="addr-name">Recipient Name</label>
              <input
                id="addr-name"
                className={`form-input ${errors.fullName ? 'form-input--error' : ''}`}
                value={form.fullName}
                onChange={(e) => setForm({ ...form, fullName: e.target.value })}
              />
              {errors.fullName && <span className="form-error">{errors.fullName}</span>}
            </div>
            <div className="form-field">
              <label className="form-label" htmlFor="addr-phone">Phone</label>
              <input
                id="addr-phone"
                className={`form-input ${errors.phone ? 'form-input--error' : ''}`}
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
              />
              {errors.phone && <span className="form-error">{errors.phone}</span>}
            </div>
            <div className="form-field">
              <label className="form-label" htmlFor="addr-line1">Street Address</label>
              <input
                id="addr-line1"
                className={`form-input ${errors.line1 ? 'form-input--error' : ''}`}
                value={form.line1}
                onChange={(e) => setForm({ ...form, line1: e.target.value })}
              />
              {errors.line1 && <span className="form-error">{errors.line1}</span>}
            </div>
            <div className="form-field">
              <label className="form-label" htmlFor="addr-city">City</label>
              <input
                id="addr-city"
                className={`form-input ${errors.city ? 'form-input--error' : ''}`}
                value={form.city}
                onChange={(e) => setForm({ ...form, city: e.target.value })}
              />
              {errors.city && <span className="form-error">{errors.city}</span>}
            </div>
            <div className="form-field">
              <label className="form-label" htmlFor="addr-zip">Postal Code</label>
              <input
                id="addr-zip"
                className={`form-input ${errors.postalCode ? 'form-input--error' : ''}`}
                value={form.postalCode}
                onChange={(e) => setForm({ ...form, postalCode: e.target.value })}
              />
              {errors.postalCode && <span className="form-error">{errors.postalCode}</span>}
            </div>
          </div>
          <label className="filter-option" style={{ marginBlock: '1rem' }}>
            <input
              type="checkbox"
              checked={form.isDefault}
              onChange={(e) => setForm({ ...form, isDefault: e.target.checked })}
            />
            <span>Set as default shipping address</span>
          </label>
          <button type="submit" className="btn btn--primary btn--sm">
            Save Address
          </button>
        </form>
      )}

      <div className="address-grid">
        {addresses.map((addr) => (
          <article key={addr.id} className="address-card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span className="eyebrow">{addr.label}</span>
              {addr.isDefault && <span className="badge badge--light">Default</span>}
            </div>
            <strong>{addr.fullName}</strong>
            <span style={{ fontSize: '0.875rem', color: 'var(--color-ink-secondary)' }}>
              {addr.line1}
              <br />
              {addr.city}, {addr.state} {addr.postalCode}
              <br />
              {addr.country}
            </span>
            <span style={{ fontSize: '0.8125rem', color: 'var(--color-ink-muted)' }}>
              {addr.phone}
            </span>
            <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.65rem' }}>
              {!addr.isDefault && (
                <button
                  type="button"
                  className="btn btn--ghost btn--sm"
                  onClick={() => setDefaultAddress(addr.id)}
                >
                  Make Default
                </button>
              )}
              <button
                type="button"
                className="btn btn--ghost btn--sm"
                onClick={() => deleteAddress(addr.id)}
                aria-label="Delete address"
              >
                <Trash2 size={13} />
              </button>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
