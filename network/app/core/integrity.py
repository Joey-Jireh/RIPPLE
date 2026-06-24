import hashlib

def compute_sha256(filepath: str) -> str:
    """Compute SHA-256 hash of a file in chunks (handles large files safely)."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()
