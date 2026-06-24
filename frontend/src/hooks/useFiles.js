import { useState, useEffect } from "react";
import { getFiles } from "../api/ripple";

export function useFiles(filters = {}) {
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    setLoading(true);
    getFiles(filters)
      .then((res) => setFiles(res.data.files))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [JSON.stringify(filters)]);

  return { files, loading, error };
}
