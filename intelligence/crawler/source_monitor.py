"""
Visits registered crawler sources, detects new or updated files,
and queues them for caching via the backend API.
"""
import httpx
from crawler.hash_checker import has_changed

BACKEND_URL = "http://localhost:8000/api/v1"

def crawl_all_sources():
    # TODO: fetch sources from GET /crawler/sources
    # TODO: for each source URL, check for new/updated files
    # TODO: compare SHA-256 hashes — if changed, POST /admin/fetch
    pass
