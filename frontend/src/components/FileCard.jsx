import { Link } from "react-router-dom";
import Badge from "./Badge.jsx";
import { fileKind, formatBytes, formatDateShort, formatDownloads } from "../utils/format.js";

/**
 * One cached file in the browser grid (Week 3). The whole card links
 * to the detail page; download lives there so access counts stay honest.
 */
export default function FileCard({ file }) {
  const kind = fileKind(file.content_type);
  return (
    <Link to={`/files/${file.id}`} className="file-card">
      <div className="file-card-top">
        <Badge variant={`kind-${kind}`}>{kind}</Badge>
        <Badge variant="course">{file.course_code}</Badge>
        {file.is_pinned && <Badge variant="pinned">Pinned</Badge>}
      </div>
      <h3>{file.name}</h3>
      <div className="file-card-meta">
        <span>{formatBytes(file.file_size)}</span>
        <span>{formatDownloads(file.access_count)}</span>
        <span>Cached {formatDateShort(file.fetch_date)}</span>
      </div>
    </Link>
  );
}
