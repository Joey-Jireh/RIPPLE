import { useEffect, useState } from "react";

/**
 * Search input (Week 3). Debounces typing by 350ms so we do not hit
 * GET /files on every keystroke - kind to a node serving 500 students.
 */
export default function SearchBar({ value, onChange, placeholder = "Search files, e.g. past questions" }) {
  const [text, setText] = useState(value ?? "");

  // Keep local text in sync if the parent resets the query.
  useEffect(() => setText(value ?? ""), [value]);

  useEffect(() => {
    const t = setTimeout(() => {
      if (text !== value) onChange(text);
    }, 350);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [text]);

  return (
    <div className="search">
      <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
        <circle cx="7" cy="7" r="5" stroke="currentColor" strokeWidth="2" />
        <path d="M11 11l3.5 3.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      </svg>
      <input
        type="search"
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder={placeholder}
        aria-label="Search cached files"
      />
    </div>
  );
}
