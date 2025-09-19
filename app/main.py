from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import ocr, face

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
app.include_router(ocr.router, prefix="/ocr", tags=["OCR"])
app.include_router(face.router, prefix="/face", tags=["Face Recognition"])
