from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.ml.prefetcher import get_heuristic_prefetch_candidates, get_ml_prefetch_candidates

router = APIRouter(tags=["Pre-Fetch"])

@router.get("/prefetch/queue")
def view_prefetch_queue(db: Session = Depends(get_db)):
    """
    Matches API Contract: GET /prefetch/queue
    Combines Heuristic and ML prediction candidates[cite: 1, 2].
    """
    heuristic_ids = set(get_heuristic_prefetch_candidates(db, request_threshold=5))
    ml_ids = set(get_ml_prefetch_candidates(db))
    
    now_iso = datetime.now(timezone.utc).isoformat()
    queue = []
    
    all_candidate_ids = heuristic_ids.union(ml_ids)
    
    for fid in all_candidate_ids:
        reason = "ml" if fid in ml_ids else "heuristic"
        queue.append({
            "file_id": fid,
            "reason": reason, # "heuristic" | "ml"
            "scheduled_at": now_iso
        })
        
    return {"queue": queue}