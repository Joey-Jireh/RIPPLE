"""
Exposes recommendation results to the backend via a simple internal endpoint.
The backend's GET /files/{id}/recommendations proxies to this.
"""
from fastapi import APIRouter
router = APIRouter()

@router.get("/internal/recommend/{file_id}")
async def recommend(file_id: int, limit: int = 5):
    # TODO: load model, call recommend(), return results
    pass
