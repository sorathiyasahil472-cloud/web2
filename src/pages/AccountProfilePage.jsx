import { useState } from 'react';
import { useAuth } from '../hooks/useAuth';
import { useCart } from '../hooks/useCart';
import { extractApiError } from '../services/apiClient';
import { validateEmail, validateRequired } from '../utils/validators';

export default function AccountProfilePage() {
  const { user, updateProfile } = useAuth();
  const { showToast } = useCart();

  const [form, setForm] = useState({
    name: user?.name || '',
    email: user?.email || '',
    phone: user?.phone || '',
  });
  const [errors, setErrors] = useState({});
  const [saving, setSaving] = useState(false);

  const handleSave = async (e) => {
    e.preventDefault();
    const next = {};
    if (!validateRequired(form.name)) next.name = 'Name is required.';
    if (!validateEmail(form.email)) next.email = 'Valid email is required.';
    setErrors(next);
    if (Object.keys(next).length > 0) return;

    setSaving(true);
    try {
      await updateProfile(form);
      showToast('Profile details updated');
    } catch (err) {
      setErrors({ submit: extractApiError(err, 'Unable to update profile.') });
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="account-card">
      <span className="eyebrow">Member Dossier</span>
      <h2 className="display-title" style={{ fontSize: '1.85rem', marginBlock: '0.35rem 1.25rem' }}>
        Profile Details
      </h2>

      <form
        onSubmit={handleSave}
        style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxWidth: '520px' }}
        noValidate
      >
        {errors.submit && <span className="form-error">{errors.submit}</span>}

        <div className="form-field">
          <label className="form-label" htmlFor="prof-name">Full Name</label>
          <input
            id="prof-name"
            className={`form-input ${errors.name ? 'form-input--error' : ''}`}
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
          />
          {errors.name && <span className="form-error">{errors.name}</span>}
        </div>

        <div className="form-field">
          <label className="form-label" htmlFor="prof-email">Email</label>
          <input
            id="prof-email"
            type="email"
            className={`form-input ${errors.email ? 'form-input--error' : ''}`}
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
          />
          {errors.email && <span className="form-error">{errors.email}</span>}
        </div>

        <div className="form-field">
          <label className="form-label" htmlFor="prof-phone">Phone</label>
          <input
            id="prof-phone"
            className="form-input"
            value={form.phone}
            onChange={(e) => setForm({ ...form, phone: e.target.value })}
          />
        </div>

        <div>
          <button type="submit" className="btn btn--primary" disabled={saving}>
            {saving ? 'Saving...' : 'Save Changes'}
          </button>
        </div>
      </form>
    </div>
  );
}
