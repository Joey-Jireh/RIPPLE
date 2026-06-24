import { useAdminStats } from "../hooks/useAdminStats";
import BandwidthCounter from "../components/admin/BandwidthCounter";
import AccessHeatmap from "../components/admin/AccessHeatmap";

export default function AdminDashboard() {
  const { stats, heatmap } = useAdminStats();

  return (
    <main>
      <h1>RIPPLE — Admin</h1>
      <BandwidthCounter bytes={stats?.bandwidth_saved_bytes} />
      <AccessHeatmap heatmap={heatmap} />
    </main>
  );
}
