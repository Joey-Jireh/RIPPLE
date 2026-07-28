/** The RIPPLE mark: three rings spreading from one drop. */
export default function RippleMark({ size = 26, tone = "var(--aqua)" }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" fill="none" aria-hidden="true">
      <circle cx="16" cy="16" r="3.5" fill={tone} />
      <circle cx="16" cy="16" r="8.5" stroke={tone} strokeOpacity="0.8" strokeWidth="2" />
      <circle cx="16" cy="16" r="14" stroke={tone} strokeOpacity="0.38" strokeWidth="2" />
    </svg>
  );
}
