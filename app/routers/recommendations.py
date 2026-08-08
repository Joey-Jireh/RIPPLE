from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.ml.recommender import generate_file_recommendations

router = APIRouter(tags=["Recommendations"])

@router.get("/files/{file_id}/recommendations")
def get_file_recommendations(file_id: int, limit: int = Query(5), db: Session = Depends(get_db)):
    """
    Matches API Contract: GET /files/{file_id}/recommendations
    """
    recs = generate_file_recommendations(db, file_id=file_id, limit=limit)
    return {"recommendations": recs}