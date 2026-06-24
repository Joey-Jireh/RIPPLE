export default function SearchBar({ onSearch }) {
  return (
    <input
      type="text"
      placeholder="Search by filename or keyword..."
      onChange={(e) => onSearch(e.target.value)}
      style={{ width: "100%", padding: "0.5rem", marginBottom: "1rem" }}
    />
  );
}
