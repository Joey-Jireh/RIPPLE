import { formatBytes } from "../../utils/formatBytes";
import { getDownloadUrl } from "../../api/ripple";

export default function FileCard({ file }) {
  return (
    <div className="file-card">
      <h3>{file.name}</h3>
      <p>{file.dept} · {file.course_code}</p>
      <p>{formatBytes(file.file_size)}</p>
      <a href={getDownloadUrl(file.id)} download>Download</a>
    </div>
  );
}
