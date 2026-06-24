import { useState, useEffect } from "react";
import { getRecommendations } from "../../api/ripple";

export default function Recommendations({ fileId }) {
  const [recs, setRecs] = useState([]);

  useEffect(() => {
    if (fileId) getRecommendations(fileId).then((r) => setRecs(r.data.recommendations));
  }, [fileId]);

  if (!recs.length) return null;

  return (
    <div>
      <h4>Students also downloaded</h4>
      <ul>
        {recs.map((r) => <li key={r.id}>{r.name} ({r.course_code})</li>)}
      </ul>
    </div>
  );
}
