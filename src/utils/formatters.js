/**
 * Format a numeric amount in USD with zero or two decimals cleanly.
 */
export function formatPrice(amount) {
  const num = Number(amount) || 0;
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: num % 1 === 0 ? 0 : 2,
  }).format(num);
}

/**
 * Compute final unit price after percentage discount.
 */
export function getDiscountedPrice(price, discount = 0) {
  if (!discount || discount <= 0) return Number(price);
  return Math.round(Number(price) * (1 - Number(discount) / 100));
}

/**
 * Format ISO date string into an editorial date label.
 */
export function formatDate(isoDate) {
  if (!isoDate) return '';
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  }).format(new Date(isoDate));
}
