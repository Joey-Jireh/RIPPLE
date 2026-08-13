from app.core.database import get_engine, get_session_factory, get_db

engine = get_engine()
SessionLocal = get_session_factory()