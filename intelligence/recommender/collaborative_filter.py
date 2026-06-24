"""
Item-based collaborative filtering recommender.
Identifies files frequently co-downloaded by students in the same dept/course.
"""
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

def build_cooccurrence_matrix(access_logs: pd.DataFrame) -> pd.DataFrame:
    """Build a file-file co-occurrence matrix from access logs."""
    # TODO: pivot access_logs into user-file matrix, compute cosine similarity
    pass

def recommend(file_id: int, matrix, top_n: int = 5) -> list:
    """Return top N related file IDs for a given file."""
    # TODO: return sorted list of (file_id, score) tuples
    pass
