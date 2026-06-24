from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import files, admin, health

app = FastAPI(title="RIPPLE API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(files.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(health.router, prefix="/api/v1")
