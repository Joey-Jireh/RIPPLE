import { formatBytes } from "../../utils/formatBytes";

export default function BandwidthCounter({ bytes }) {
  return (
    <div className="stat-card">
      <h3>Bandwidth Saved</h3>
      <p className="stat-value">{formatBytes(bytes ?? 0)}</p>
    </div>
  );
}
