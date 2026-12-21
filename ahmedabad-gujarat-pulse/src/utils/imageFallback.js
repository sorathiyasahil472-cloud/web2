/**
 * Generates a crisp editorial placeholder SVG data URI when an image fails to load.
 */
export function getEditorialFallback(title = 'Ahmedabad & Gujarat Pulse', category = 'News') {
  const safeTitle = String(title).slice(0, 44).replace(/[<>&"']/g, '');
  const safeCategory = String(category).toUpperCase().replace(/[<>&"']/g, '');
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="800" height="500" viewBox="0 0 800 500">
      <rect width="800" height="500" fill="#F3F4F6"/>
      <rect x="0" y="0" width="800" height="6" fill="#C81E1E"/>
      <rect x="48" y="48" width="140" height="28" fill="#111827"/>
      <text x="60" y="67" font-family="Inter, Arial, sans-serif" font-size="12" font-weight="700" fill="#FFFFFF" letter-spacing="1.2">${safeCategory}</text>
      <text x="48" y="250" font-family="Georgia, serif" font-size="30" font-weight="700" fill="#111827">${safeTitle}</text>
      <text x="48" y="446" font-family="Inter, Arial, sans-serif" font-size="14" font-weight="600" fill="#6B7280">AHMEDABAD &amp; GUJARAT PULSE — EDITORIAL ARCHIVE</text>
    </svg>
  `.trim();
  return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`;
}

export function handleImageError(event, title, category) {
  const target = event.currentTarget;
  if (target.dataset.fallbackApplied) return;
  target.dataset.fallbackApplied = 'true';
  target.src = getEditorialFallback(title, category);
}
