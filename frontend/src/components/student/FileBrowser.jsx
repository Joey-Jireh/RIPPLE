import { useState } from "react";
import { useFiles } from "../../hooks/useFiles";
import FileCard from "./FileCard";
import SearchBar from "./SearchBar";

export default function FileBrowser() {
  const [filters, setFilters] = useState({});
  const { files, loading, error } = useFiles(filters);

  if (loading) return <p>Loading resources...</p>;
  if (error) return <p>Error: {error}</p>;

  return (
    <div>
      <SearchBar onSearch={(q) => setFilters((f) => ({ ...f, q }))} />
      <div className="file-grid">
        {files.map((file) => <FileCard key={file.id} file={file} />)}
      </div>
    </div>
  );
}
