from fastapi import APIRouter, Depends, UploadFile, File
from app.models.auth import User
from app.services import recognize
from app.utils.auth_utils import get_current_active_user

router = APIRouter()

@router.post("/compare")
async def compare_faces(
    file1: UploadFile = File(...), 
    file2: UploadFile = File(...), 
    current_user: User = Depends(get_current_active_user)
):
    img1 = await file1.read()
    img2 = await file2.read()
    score = recognize.compare_faces(img1, img2)
    return {"status": "success", "similarity_score": score}

@router.post("/estimate-age")
async def estimate_age(file: UploadFile = File(...), current_user: User = Depends(get_current_active_user)):
    img_bytes = await file.read()
    result = recognize.estimate_age(img_bytes)
    return {"status": "success", "data": result}

@router.post("/anti-spoofing")
async def anti_spoofing(file: UploadFile = File(...), current_user: User = Depends(get_current_active_user)):
    img_bytes = await file.read()
    result = recognize.anti_spoofing(img_bytes)
    return {"status": "success", "data": result}