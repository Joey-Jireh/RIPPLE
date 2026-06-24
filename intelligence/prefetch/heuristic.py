"""
Heuristic pre-fetch baseline:
Any file requested more than HEURISTIC_THRESHOLD times within a rolling
HEURISTIC_WINDOW_DAYS window is queued for pre-fetch during off-peak hours.
"""
import os

THRESHOLD = int(os.getenv("HEURISTIC_THRESHOLD", 10))
WINDOW_DAYS = int(os.getenv("HEURISTIC_WINDOW_DAYS", 7))

def get_prefetch_candidates(db_session) -> list:
    """Return file IDs that exceed the popularity threshold in the rolling window."""
    # TODO: query access_logs for files with access_count > THRESHOLD in last WINDOW_DAYS
    pass
