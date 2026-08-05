import { CONFIG } from "../config.js";

/**
 * Year filter (v1.2). RIPPLE only serves the Dept. of Computer
 * Science, so the old department picker became a single year picker
 * whose default option, "All resources", shows every cached file.
 *
 * The separate course dropdown was removed in v1.2 - students filter
 * by year (or search by keyword) only. Course-level filtering still
 * works via the URL (?course=CSM281) and the API layer still accepts
 * it, so nothing downstream had to change.
 */
export default function FilterChips({ year, onChange }) {
  return (
    <select
      className="select"
      value={year}
      aria-label="Filter by year"
      onChange={(e) => onChange({ year: e.target.value, course: "" })}
    >
      <option value="">All resources</option>
      {CONFIG.YEARS.map((y) => (
        <option key={y.code} value={y.code}>
          {y.name}
        </option>
      ))}
    </select>
  );
}
