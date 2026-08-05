import { Link, useParams } from "react-router-dom";
import { api } from "../api/index.js";
import { useApi } from "../hooks/useApi.js";
import { CONFIG, yearForCourse } from "../config.js";
import Badge from "../components/Badge.jsx";
import { ErrorState, Loading } from "../components/States.jsx";
import {
  fileKind,
  formatBytes,
  formatDate,
  formatDownloads,
} from "../utils/format.js";

/**
 * File detail page (Week 3 deliverable).
 * GET /files/{id} for metadata; the Download button points the browser
 * at GET /files/{id}/download, which streams the file and increments
 * the access count on the backend.
 */
export default function FileDetail() {
  const { id } = useParams();
  const { data: file, loading, error, reload } = useApi(() => api.getFile(id), [id]);

  if (loading) return <Loading label="Fetching file details…" />;
  if (error) return <ErrorState error={error} onRetry={reload} />;

  const kind = fileKind(file.content_type);
  const downloadUrl = api.fileDownloadUrl(file.id);

  return (
    <>
      <Link to="/" className="back-link">
        ← All files
      </Link>

      <div className="detail-head">
        <div className="detail-badges">
          <Badge variant={`kind-${kind}`}>{kind}</Badge>
          <Badge variant="course">
            {yearForCourse(file.course_code)?.name ?? file.dept} · {file.course_code}
          </Badge>
          {file.is_pinned && <Badge variant="pinned">Pinned — always kept in cache</Badge>}
        </div>

        <h1>{file.name}</h1>

        <div className="detail-actions">
          {downloadUrl ? (
            <a className="btn btn-primary" href={downloadUrl}>
              Download · {formatBytes(file.file_size)}
            </a>
          ) : (
            <button
              className="btn btn-primary"
              onClick={() =>
                window.alert(
                  "Mock mode: downloads start working at the Week 4 integration checkpoint, once CONFIG.USE_MOCK is false and the node is running."
                )
              }
            >
              Download · {formatBytes(file.file_size)}
            </button>
          )}
          <span className="zero-data-note">Served from campus — uses no internet data</span>
        </div>

        {CONFIG.USE_MOCK && (
          <p className="notice info">
            Mock mode is on. This page is rendering sample data from
            src/api/mockData.js.
          </p>
        )}
      </div>

      <table className="meta-table">
        <tbody>
          <tr>
            <th scope="row">Size</th>
            <td>{formatBytes(file.file_size)}</td>
          </tr>
          <tr>
            <th scope="row">Type</th>
            <td>{file.content_type}</td>
          </tr>
          <tr>
            <th scope="row">Downloads so far</th>
            <td>{formatDownloads(file.access_count)}</td>
          </tr>
          <tr>
            <th scope="row">Cached on</th>
            <td>{formatDate(file.fetch_date)}</td>
          </tr>
          <tr>
            <th scope="row">Last accessed</th>
            <td>{formatDate(file.last_accessed)}</td>
          </tr>
          <tr>
            <th scope="row">Original source</th>
            <td className="mono">{file.original_url}</td>
          </tr>
          <tr>
            <th scope="row">SHA-256</th>
            <td className="mono">{file.sha256_hash}</td>
          </tr>
        </tbody>
      </table>

      {/* Placeholders keep the layout honest about what ships next. */}
      <div className="coming-soon">
        <strong>Study assistant</strong> — ask questions about this document,
        get summaries and practice questions. Arrives in Week 5.
      </div>
      <div className="coming-soon">
        <strong>Related files</strong> — materials other students in{" "}
        {file.course_code} downloaded alongside this one. Arrives in Week 6.
      </div>
    </>
  );
}
