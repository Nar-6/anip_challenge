import cv2
import pytesseract
import numpy as np
import re
import json


# ⚠️ Indiquer le chemin complet de tesseract.exe sur Windows
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


# Charger ton JSON depuis un fichier
with open(r"app\utils\formats_identite_afrique.json", "r", encoding="utf-8") as f:
    DOCUMENTS = json.load(f)


def get_type_doc(text: str, pays_iso: str, rules: dict = DOCUMENTS):
    # text_lower = text.lower()
    pays_docs = rules.get(pays_iso, {})

    for doc_type, info in pays_docs.items():
        regex_str = info.get('regex')
        longueur = info.get("longueur")

        if not regex_str:
            continue

        match = re.findall(regex_str, text)
        print(match)
        if match:
            value = match[0]  # extrait le numéro trouvé
            if not longueur or len(value) == longueur:
                return doc_type

    return None


def preprocess_image(image):
    """Prétraitement pour améliorer la qualité de l'image avant OCR"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return thresh


def parse_ceedao(text):
    parsed = {
        "nom": None,
        "prenom": None,
        "date_naissance": None,
        "numero_carte": None
    }

    # Utiliser une approche par lignes
    lines = text.split('\n')
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Nom
        if re.match(r"Nom\s*/\s*Surname", line, re.IGNORECASE) and i+1 < len(lines):
            parsed["nom"] = lines[i+1].strip()
        
        # Prénom
        elif re.match(r"Pr[ée]noms?\s*/\s*First names?", line, re.IGNORECASE) and i+1 < len(lines):
            parsed["prenom"] = lines[i+1].strip()
        
        # Date de naissance
        elif re.search(r"Date de naiss|Date of birth", line, re.IGNORECASE):
            # Chercher la date dans la même ligne ou la suivante
            date_match = re.search(r"(\d{2}/\d{2}/\d{4})", line)
            if not date_match and i+1 < len(lines):
                date_match = re.search(r"(\d{2}/\d{2}/\d{4})", lines[i+1])
            if date_match:
                parsed["date_naissance"] = date_match.group(1)
        
        # Numéro de carte
        elif re.search(r"Numéro de carte\s*/\s*Card number", line, re.IGNORECASE):
            num_match = re.search(r"(\d+)", line)
            if not num_match and i+1 < len(lines):
                num_match = re.search(r"(\d+)", lines[i+1])
            if num_match:
                parsed["numero_carte"] = num_match.group(1)

    return parsed
  

def extract_text(image_bytes: bytes, pays_iso: str) -> dict:
    """Extraction OCR depuis une image uploadée (bytes via FastAPI)"""
    # Convertir les bytes en image OpenCV
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        return {"error": "Impossible de lire l'image"}

    processed = preprocess_image(img)

    text = pytesseract.image_to_string(processed, lang="fra")
    print(get_type_doc(text, pays_iso))

    # Exemple de parsing simple (à améliorer avec regex / NLP)
    print(text)
    result = {
        "raw_text": text.strip(),
        "parsed": parse_ceedao(text)
    }

    return result
