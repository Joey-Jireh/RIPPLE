/** Headline number card for the admin overview (Week 4). */
export default function StatCard({ label, value, hint, meter }) {
  return (
    <div className="stat-card">
      <div className="label">{label}</div>
      <div className="value">{value}</div>
      {hint && <div className="hint">{hint}</div>}
      {typeof meter === "number" && (
        <div className="meter" role="progressbar" aria-valuenow={Math.round(meter * 100)} aria-valuemin="0" aria-valuemax="100">
          <span style={{ width: `${Math.min(100, Math.round(meter * 100))}%` }} />
        </div>
      )}
    </div>
  );
}
