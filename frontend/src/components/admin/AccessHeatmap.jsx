/**
 * Renders a 7x24 heatmap of file access counts.
 * Data shape: heatmap[day][hour] = count (day 0=Mon, hour 0=midnight)
 */
export default function AccessHeatmap({ heatmap }) {
  if (!heatmap) return <p>Loading heatmap...</p>;
  const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

  return (
    <div style={{ overflowX: "auto" }}>
      <h3>Access Pattern Heatmap</h3>
      {/* TODO: render with Recharts or SVG grid */}
      <pre>{JSON.stringify(heatmap, null, 2)}</pre>
    </div>
  );
}
