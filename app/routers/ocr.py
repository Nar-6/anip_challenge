import json
from fastapi import APIRouter, Depends, UploadFile, File
from app.models.auth import User
from app.services import imageOcr, extractExcelTable, extractCsvTable, extractPdfTable, ocrAmeliored
from app.utils.auth_utils import get_current_active_user

router = APIRouter()

@router.post("/idcard")
async def extract_idcard(file: UploadFile = File(...), current_user: User = Depends(get_current_active_user)):
    content = await file.read()
    result = imageOcr.extract_text(content, 'BJ')
    return {"status": "success", "data": result}


@router.post("/excel")
async def extract_excel(file: UploadFile = File(...), current_user: User = Depends(get_current_active_user)):
    content = await file.read()
    result = extractExcelTable.extract_tables_from_excel(content)
    return {"status": "success", "data": json.dumps(result, ensure_ascii=False)}


@router.post("/pdf")
async def extract_pdf(file: UploadFile = File(...), current_user: User = Depends(get_current_active_user)):
    content = await file.read()
    result = extractPdfTable.extract_pdf_structure(content)
    return {"status": "success", "data": json.dumps(result, ensure_ascii=False)}


@router.post("/csv")
async def extract_csv(file: UploadFile = File(...), current_user: User = Depends(get_current_active_user)):
    content = await file.read()
    result = extractCsvTable.extract_text(content)
    return {"status": "success", "data": result}
