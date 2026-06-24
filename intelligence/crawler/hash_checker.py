import hashlib
import httpx

def remote_sha256(url: str) -> str:
    """Stream-download a remote file and compute its SHA-256 without saving."""
    sha256 = hashlib.sha256()
    with httpx.stream("GET", url) as r:
        for chunk in r.iter_bytes(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def has_changed(url: str, known_hash: str) -> bool:
    return remote_sha256(url) != known_hash
