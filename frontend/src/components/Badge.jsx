/** Small labelled chip: file kind, course code, pinned, ok/bad status. */
export default function Badge({ children, variant = "", className = "" }) {
  return <span className={`badge ${variant} ${className}`.trim()}>{children}</span>;
}
