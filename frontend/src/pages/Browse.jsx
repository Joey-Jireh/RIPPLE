import { useSearchParams } from "react-router-dom";
import { api } from "../api/index.js";
import { useApi } from "../hooks/useApi.js";
import { CONFIG } from "../config.js";
import SearchBar from "../components/SearchBar.jsx";
import FilterChips from "../components/FilterChips.jsx";
import FileCard from "../components/FileCard.jsx";
import Pagination from "../components/Pagination.jsx";
import { EmptyState, ErrorState, Loading } from "../components/States.jsx";

/**
 * Student file browser (Week 3 deliverable; year filter added v1.1).
 *
 * All state (q, year, course, offset) lives in the URL so students can
 * share links like /?year=2&course=CSM281&q=past+questions and the
 * back button behaves properly. RIPPLE only serves the Dept. of
 * Computer Science, so `dept` is always CONFIG.DEPT and is never a
 * user-facing choice - "year" replaces it as the top-level filter.
 */
export default function Browse() {
  const [params, setParams] = useSearchParams();
  const q = params.get("q") ?? "";
  const year = params.get("year") ?? "";
  const course = params.get("course") ?? "";
  const offset = Number(params.get("offset") ?? 0);
  const limit = CONFIG.PAGE_SIZE;

  const { data, loading, error, reload } = useApi(
    () => api.listFiles({ q, dept: CONFIG.DEPT, course, year, limit, offset }),
    [q, course, year, offset]
  );

  function update(next) {
    const merged = { q, year, course, offset: 0, ...next };
    const clean = {};
    for (const [k, v] of Object.entries(merged)) {
      if (v !== "" && v !== 0 && v !== "0") clean[k] = v;
    }
    setParams(clean);
  }

  const files = data?.files ?? [];
  const isFiltering = q || year || course;

  function goToOffset(nextOffset) {
    setParams((p) => {
      const n = new URLSearchParams(p);
      if (nextOffset > 0) n.set("offset", String(nextOffset));
      else n.delete("offset");
      return n;
    });
    window.scrollTo({ top: 0 });
  }

  return (
    <>
      <section className="hero">
        <h1>Every file you need is already on campus.</h1>
        <p>
          Browse lecture slides, past questions and recordings served straight
          from the RIPPLE node — full speed, no internet data used.
        </p>
      </section>

      <div className="toolbar">
        <SearchBar value={q} onChange={(text) => update({ q: text })} />
        <FilterChips year={year} onChange={(f) => update(f)} />
      </div>

      {loading && <Loading label="Checking the cache…" />}

      {!loading && error && <ErrorState error={error} onRetry={reload} />}

      {!loading && !error && files.length === 0 && (
        <>
          <EmptyState
            title={
              offset > 0
                ? "Nothing more to show"
                : isFiltering
                ? "No files match"
                : "The cache is empty"
            }
          >
            {offset > 0
              ? "You've reached the end of the list. Head back to the previous page."
              : isFiltering
              ? "Try a different keyword, or clear the year filter."
              : "New materials appear here automatically once the crawler runs."}
          </EmptyState>

          {offset > 0 && (
            <nav className="pagination" aria-label="Pagination">
              <button
                className="btn btn-quiet btn-sm"
                onClick={() => goToOffset(Math.max(0, offset - limit))}
              >
                ← Previous
              </button>
            </nav>
          )}
        </>
      )}

      {!loading && !error && files.length > 0 && (
        <>
          <div className="file-grid">
            {files.map((f) => (
              <FileCard key={f.id} file={f} />
            ))}
          </div>
          <Pagination
            offset={offset}
            limit={limit}
            count={files.length}
            onPage={goToOffset}
          />
        </>
      )}
    </>
  );
}
