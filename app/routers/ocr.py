from fastapi import APIRouter, UploadFile, File
from app.services import imageOcr, extractExcelTable, extractCsvTable, extractPdfTable, ocrAmeliored

router = APIRouter()

@router.post("/idcard")
async def extract_idcard(file: UploadFile = File(...)):
    content = await file.read()
    result = imageOcr.extract_text(content, 'BJ')
    return {"status": "success", "data": result}


@router.post("/excel")
async def extract_excel(file: UploadFile = File(...)):
    content = await file.read()
    result = extractExcelTable.extract_text(content)
    return {"status": "success", "data": result}


@router.post("/pdf")
async def extract_pdf(file: UploadFile = File(...)):
    content = await file.read()
    result = extractPdfTable.extract_text(content)
    return {"status": "success", "data": result}


@router.post("/csv")
async def extract_csv(file: UploadFile = File(...)):
    content = await file.read()
    result = extractCsvTable.extract_text(content)
    return {"status": "success", "data": result}
