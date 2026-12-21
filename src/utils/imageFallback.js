/**
 * Generates an inline SVG fallback data URI in THE DRIP VAULT monochrome editorial aesthetic
 * so product and brand media never display broken image icons.
 */
export function createEditorialPlaceholder(label = 'THE DRIP VAULT', subtitle = 'ARCHIVE EDITION') {
  const safeLabel = String(label).replace(/[<>&"']/g, '').slice(0, 28);
  const safeSub = String(subtitle).replace(/[<>&"']/g, '').slice(0, 32);
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="800" height="1060" viewBox="0 0 800 1060">
      <rect width="800" height="1060" fill="#efede9"/>
      <rect x="36" y="36" width="728" height="988" fill="none" stroke="#d4d1ca" stroke-width="2"/>
      <text x="400" y="490" text-anchor="middle" font-family="Georgia, serif" font-size="38" font-weight="600" letter-spacing="6" fill="#171717">${safeLabel}</text>
      <text x="400" y="545" text-anchor="middle" font-family="Arial, sans-serif" font-size="14" font-weight="600" letter-spacing="5" fill="#737373">${safeSub}</text>
    </svg>
  `.trim();
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}

export function handleImageError(event, label, subtitle) {
  const img = event.currentTarget;
  if (img.dataset.fallbackApplied === 'true') return;
  img.dataset.fallbackApplied = 'true';
  img.src = createEditorialPlaceholder(label, subtitle);
}
