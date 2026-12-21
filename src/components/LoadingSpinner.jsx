export default function LoadingSpinner({ label = 'Loading Vault Archive' }) {
  return (
    <div className="loading-spinner" role="status" aria-live="polite">
      <div className="loading-spinner__ring" />
      <span className="loading-spinner__text">{label}</span>
    </div>
  );
}
