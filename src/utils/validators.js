export function validateEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(email || '').trim());
}

export function validateRequired(value) {
  return String(value || '').trim().length > 0;
}

export function validateMinLength(value, min = 6) {
  return String(value || '').trim().length >= min;
}

export function validatePhone(phone) {
  return /^[+\d\s()-]{7,18}$/.test(String(phone || '').trim());
}

export function validatePostalCode(code) {
  return /^[A-Za-z0-9\s-]{3,10}$/.test(String(code || '').trim());
}
