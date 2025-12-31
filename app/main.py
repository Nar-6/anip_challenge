from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import auth, ocr, face
from app.database import create_tables
from app.seeds.main_seeder import run_all_seeds

# Create tables
create_tables()

# Run seeds
run_all_seeds()

app = FastAPI(title="ANIP Challenge API", version="1.0.0")

# Autoriser frontend (si tu fais une app React/Vue/Streamlit)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth.router)
app.include_router(ocr.router, prefix="/ocr", tags=["OCR"])
app.include_router(face.router, prefix="/face", tags=["Face Recognition"])


@app.get("/")
async def root():
    return {"message": "ANIP Challenge API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}