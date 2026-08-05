/** Loading / error / empty states shared by every page. */

export function Loading({ label = "Loading…" }) {
  return (
    <div className="state" role="status" aria-live="polite">
      <div className="spinner" />
      <p>{label}</p>
    </div>
  );
}

export function ErrorState({ error, onRetry }) {
  return (
    <div className="state" role="alert">
      <h3>Something went wrong{error?.code ? ` (${error.code})` : ""}</h3>
      <p>{error?.message || "Unknown error."}</p>
      {onRetry && (
        <button className="btn btn-quiet" onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  );
}

export function EmptyState({ title = "Nothing here yet", children }) {
  return (
    <div className="state">
      <h3>{title}</h3>
      <p>{children}</p>
    </div>
  );
}
