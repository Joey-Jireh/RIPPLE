/**
 * Pagination (Week 3).
 *
 * The contract's list response is { files: [...] } with NO total count,
 * so we cannot show "page 2 of 7". Instead:
 *   - Previous is enabled whenever offset > 0
 *   - Next is enabled whenever the current page came back full
 *     (files.length === limit means there is probably more)
 * If the team later adds a `total` field to the contract, upgrade this
 * to numbered pages.
 */
export default function Pagination({ offset, limit, count, onPage }) {
  const page = Math.floor(offset / limit) + 1;
  const hasPrev = offset > 0;
  const hasNext = count === limit;

  if (!hasPrev && !hasNext) return null;

  return (
    <nav className="pagination" aria-label="Pagination">
      <button
        className="btn btn-quiet btn-sm"
        disabled={!hasPrev}
        onClick={() => onPage(Math.max(0, offset - limit))}
      >
        ← Previous
      </button>
      <span>Page {page}</span>
      <button
        className="btn btn-quiet btn-sm"
        disabled={!hasNext}
        onClick={() => onPage(offset + limit)}
      >
        Next →
      </button>
    </nav>
  );
}
