import cv2
import pytesseract
import numpy as np
import re
from typing import Dict, List, Any, Optional
import spacy
from langdetect import detect, LangDetectException
import json

# ⚠️ Indiquer le chemin complet de tesseract.exe sur Windows
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Charger les modèles spaCy pour le français et l'anglais
try:
    nlp_fr = spacy.load("fr_core_news_sm")
except:
    print("⚠️  Modèle français spaCy non installé. Exécutez: python -m spacy download fr_core_news_sm")
    nlp_fr = None

try:
    nlp_en = spacy.load("en_core_web_sm")
except:
    print("⚠️  Modèle anglais spaCy non installé. Exécutez: python -m spacy download en_core_web_sm")
    nlp_en = None
import cv2
import pytesseract
import numpy as np
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

# ⚠️ Indiquer le chemin complet de tesseract.exe sur Windows
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Mapping complet des champs normalisés
FIELD_MAPPING = {
    # Informations personnelles
    "nom": {
        "patterns": [
            r"(?i)nom[:\s]*([A-ZÀ-ÿ\- ]{2,})",
            r"(?i)name[:\s]*([A-ZÀ-ÿ\- ]{2,})",
            r"(?i)last name[:\s]*([A-ZÀ-ÿ\- ]{2,})",
            r"(?i)surname[:\s]*([A-ZÀ-ÿ\- ]{2,})"
        ],
        "description": "Nom de famille",
        "type": "string"
    },
    "prenom": {
        "patterns": [
            r"(?i)prenom[:\s]*([A-ZÀ-ÿ\- ]{2,})",
            r"(?i)first name[:\s]*([A-ZÀ-ÿ\- ]{2,})",
            r"(?i)given name[:\s]*([A-ZÀ-ÿ\- ]{2,})"
        ],
        "description": "Prénom(s)",
        "type": "string"
    },
    "nom_complet": {
        "patterns": [
            r"(?i)nom complet[:\s]*([A-ZÀ-ÿ\- ]{4,})",
            r"(?i)full name[:\s]*([A-ZÀ-ÿ\- ]{4,})"
        ],
        "description": "Nom complet",
        "type": "string"
    },
    "date_naissance": {
        "patterns": [
            r"(?i)date.*naissance[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})",
            r"(?i)birth.*date[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})",
            r"(?i)ddn[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})",
            r"(?i)born[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})"
        ],
        "description": "Date de naissance (JJ/MM/AAAA)",
        "type": "date"
    },
    "lieu_naissance": {
        "patterns": [
            r"(?i)lieu.*naissance[:\s]*([A-ZÀ-ÿ\- ,]{3,})",
            r"(?i)birth.*place[:\s]*([A-ZÀ-ÿ\- ,]{3,})",
            r"(?i)place of birth[:\s]*([A-ZÀ-ÿ\- ,]{3,})"
        ],
        "description": "Lieu de naissance",
        "type": "string"
    },
    "sexe": {
        "patterns": [
            r"(?i)sexe[:\s]*([MF])",
            r"(?i)gender[:\s]*([MF])",
            r"(?i)sex[:\s]*([MF])"
        ],
        "description": "Sexe (M/F)",
        "type": "string"
    },
    "nationalite": {
        "patterns": [
            r"(?i)nationalité[:\s]*([A-ZÀ-ÿ\- ]{3,})",
            r"(?i)nationality[:\s]*([A-ZÀ-ÿ\- ]{3,})"
        ],
        "description": "Nationalité",
        "type": "string"
    },
    
    # Informations du document
    "numero_document": {
        "patterns": [
            r"(?i)numéro[:\s]*([A-Z0-9\-]{6,15})",
            r"(?i)number[:\s]*([A-Z0-9\-]{6,15})",
            r"(?i)no[.\s]*([A-Z0-9\-]{6,15})",
            r"(?i)n°[.\s]*([A-Z0-9\-]{6,15})",
            r"[A-Z]{2}[\- ]?[A-Z0-9]{6,12}"
        ],
        "description": "Numéro du document",
        "type": "string"
    },
    "type_document": {
        "patterns": [
            r"(?i)(carte nationale d'identité|CNI)",
            r"(?i)(passeport|passport)",
            r"(?i)(extrait de naissance|birth certificate)",
            r"(?i)(permis de conduire|driving license)"
        ],
        "description": "Type de document",
        "type": "string"
    },
    "date_emission": {
        "patterns": [
            r"(?i)date.*émission[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})",
            r"(?i)date.*issue[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})",
            r"(?i)issued.*date[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})"
        ],
        "description": "Date d'émission",
        "type": "date"
    },
    "date_expiration": {
        "patterns": [
            r"(?i)date.*expiration[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})",
            r"(?i)expiry.*date[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})",
            r"(?i)valid until[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})"
        ],
        "description": "Date d'expiration",
        "type": "date"
    },
    "autorite_emission": {
        "patterns": [
            r"(?i)autorité.*émission[:\s]*([A-ZÀ-ÿ\- ,]{5,})",
            r"(?i)authority[:\s]*([A-ZÀ-ÿ\- ,]{5,})",
            r"(?i)issued by[:\s]*([A-ZÀ-ÿ\- ,]{5,})"
        ],
        "description": "Autorité d'émission",
        "type": "string"
    },
    
    # Informations additionnelles
    "adresse": {
        "patterns": [
            r"(?i)adresse[:\s]*([A-ZÀ-ÿ0-9\- ,]{10,})",
            r"(?i)address[:\s]*([A-ZÀ-ÿ0-9\- ,]{10,})",
            r"(?i)residence[:\s]*([A-ZÀ-ÿ0-9\- ,]{10,})"
        ],
        "description": "Adresse complète",
        "type": "string"
    },
    "ville": {
        "patterns": [
            r"(?i)ville[:\s]*([A-ZÀ-ÿ\- ]{3,})",
            r"(?i)city[:\s]*([A-ZÀ-ÿ\- ]{3,})"
        ],
        "description": "Ville",
        "type": "string"
    },
    "pays": {
        "patterns": [
            r"(?i)pays[:\s]*([A-ZÀ-ÿ\- ]{3,})",
            r"(?i)country[:\s]*([A-ZÀ-ÿ\- ]{3,})"
        ],
        "description": "Pays",
        "type": "string"
    },
    "code_postal": {
        "patterns": [
            r"(?i)code postal[:\s]*([A-Z0-9\- ]{3,10})",
            r"(?i)postal code[:\s]*([A-Z0-9\- ]{3,10})",
            r"(?i)zip code[:\s]*([A-Z0-9\- ]{3,10})"
        ],
        "description": "Code postal",
        "type": "string"
    },
    
    # Informations biométriques
    "taille": {
        "patterns": [
            r"(?i)taille[:\s]*(\d{3})\s*cm",
            r"(?i)height[:\s]*(\d{3})\s*cm"
        ],
        "description": "Taille en cm",
        "type": "number"
    },
    "couleur_yeux": {
        "patterns": [
            r"(?i)couleur.*yeux[:\s]*([A-ZÀ-ÿ\- ]{3,})",
            r"(?i)eye.*color[:\s]*([A-ZÀ-ÿ\- ]{3,})"
        ],
        "description": "Couleur des yeux",
        "type": "string"
    },
    "signes_particuliers": {
        "patterns": [
            r"(?i)signes.*particuliers[:\s]*([A-ZÀ-ÿ\- ,]{5,})",
            r"(?i)distinguishing.*marks[:\s]*([A-ZÀ-ÿ\- ,]{5,})"
        ],
        "description": "Signes particuliers",
        "type": "string"
    }
}

def extract_structured_data_advanced(text: str) -> Dict[str, Any]:
    """Extraction structurée avancée avec mapping complet"""
    structured_data = {}
    confidence_scores = {}
    
    for field, config in FIELD_MAPPING.items():
        field_value = None
        confidence = 0.0
        
        for pattern in config["patterns"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Prendre le groupe de capture s'il existe, sinon le match entier
                if match.groups():
                    candidate = match.group(1).strip()
                else:
                    candidate = match.group(0).strip()
                
                # Validation basique selon le type
                if config["type"] == "date" and is_valid_date(candidate):
                    field_value = normalize_date(candidate)
                    confidence = 0.9
                    break
                elif config["type"] == "number" and candidate.isdigit():
                    field_value = int(candidate)
                    confidence = 0.8
                    break
                elif config["type"] == "string" and len(candidate) >= 2:
                    field_value = candidate
                    confidence = 0.7
                    break
            
            if field_value:
                break
        
        structured_data[field] = field_value
        confidence_scores[f"{field}_confidence"] = confidence
    
    # Post-processing et déductions intelligentes
    structured_data = enhance_structured_data(structured_data, text)
    
    return {
        "extracted_data": structured_data,
        "confidence_scores": confidence_scores,
        "validation_status": validate_extracted_data(structured_data)
    }

def is_valid_date(date_str: str) -> bool:
    """Valider le format de date"""
    date_patterns = [
        r'\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4}',
        r'\d{4}[\/\-\.]\d{1,2}[\/\-\.]\d{1,2}'
    ]
    
    for pattern in date_patterns:
        if re.match(pattern, date_str):
            return True
    return False

def normalize_date(date_str: str) -> str:
    """Normaliser les dates en format standard"""
    try:
        # Remplacer différents séparateurs par des slashs
        normalized = re.sub(r'[\.\-]', '/', date_str)
        
        # Essayer de parser la date
        for fmt in ['%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d', '%Y/%d/%m']:
            try:
                dt = datetime.strptime(normalized, fmt)
                return dt.strftime('%d/%m/%Y')
            except ValueError:
                continue
        
        return normalized
    except:
        return date_str

def enhance_structured_data(data: Dict[str, Any], text: str) -> Dict[str, Any]:
    """Améliorer les données extraites avec des déductions intelligentes"""
    enhanced = data.copy()
    
    # Déduire le nom complet si non trouvé
    if not enhanced.get("nom_complet") and enhanced.get("nom") and enhanced.get("prenom"):
        enhanced["nom_complet"] = f"{enhanced['prenom']} {enhanced['nom']}"
    
    # Extraire le pays depuis le texte si non trouvé
    if not enhanced.get("pays"):
        country_match = re.search(r'(?i)(BENIN|SENEGAL|COTE D\'IVOIRE|MALI|NIGER|TOGO)', text)
        if country_match:
            enhanced["pays"] = country_match.group(1).upper()
    
    # Nettoyer les valeurs
    for key, value in enhanced.items():
        if isinstance(value, str):
            enhanced[key] = value.replace(':', '').replace(';', '').strip()
    
    return enhanced

def validate_extracted_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Valider la cohérence des données extraites"""
    validation = {
        "is_valid": True,
        "errors": [],
        "warnings": []
    }
    
    # Vérification des champs obligatoires
    required_fields = ["nom", "prenom", "date_naissance", "numero_document"]
    for field in required_fields:
        if not data.get(field):
            validation["errors"].append(f"Champ obligatoire manquant: {field}")
            validation["is_valid"] = False
    
    # Validation des dates
    if data.get("date_naissance"):
        try:
            datetime.strptime(data["date_naissance"], '%d/%m/%Y')
        except ValueError:
            validation["warnings"].append("Format de date de naissance invalide")
    
    # Vérification de cohérence âge/date
    if data.get("date_naissance"):
        try:
            birth_date = datetime.strptime(data["date_naissance"], '%d/%m/%Y')
            age = (datetime.now() - birth_date).days / 365
            if age < 0 or age > 120:
                validation["warnings"].append("Âge improbable détecté")
        except:
            pass
    
    return validation

def generate_export_json(ocr_result: Dict[str, Any]) -> Dict[str, Any]:
    """Générer un JSON d'export structuré et normalisé"""
    return {
        "metadata": {
            "processing_date": datetime.now().isoformat(),
            "document_type": ocr_result.get("document_type", "UNKNOWN"),
            "detected_language": ocr_result.get("detected_language", "fr"),
            "ocr_engine": "Tesseract",
            "confidence_score": calculate_overall_confidence(ocr_result)
        },
        "personal_information": {
            "nom": ocr_result["structured_data"].get("extracted_data", {}).get("nom"),
            "prenom": ocr_result["structured_data"].get("extracted_data", {}).get("prenom"),
            "nom_complet": ocr_result["structured_data"].get("extracted_data", {}).get("nom_complet"),
            "date_naissance": ocr_result["structured_data"].get("extracted_data", {}).get("date_naissance"),
            "lieu_naissance": ocr_result["structured_data"].get("extracted_data", {}).get("lieu_naissance"),
            "sexe": ocr_result["structured_data"].get("extracted_data", {}).get("sexe"),
            "nationalite": ocr_result["structured_data"].get("extracted_data", {}).get("nationalite")
        },
        "document_information": {
            "type_document": ocr_result["structured_data"].get("extracted_data", {}).get("type_document"),
            "numero_document": ocr_result["structured_data"].get("extracted_data", {}).get("numero_document"),
            "date_emission": ocr_result["structured_data"].get("extracted_data", {}).get("date_emission"),
            "date_expiration": ocr_result["structured_data"].get("extracted_data", {}).get("date_expiration"),
            "autorite_emission": ocr_result["structured_data"].get("extracted_data", {}).get("autorite_emission")
        },
        "contact_information": {
            "adresse": ocr_result["structured_data"].get("extracted_data", {}).get("adresse"),
            "ville": ocr_result["structured_data"].get("extracted_data", {}).get("ville"),
            "pays": ocr_result["structured_data"].get("extracted_data", {}).get("pays"),
            "code_postal": ocr_result["structured_data"].get("extracted_data", {}).get("code_postal")
        },
        "biometric_information": {
            "taille": ocr_result["structured_data"].get("extracted_data", {}).get("taille"),
            "couleur_yeux": ocr_result["structured_data"].get("extracted_data", {}).get("couleur_yeux"),
            "signes_particuliers": ocr_result["structured_data"].get("extracted_data", {}).get("signes_particuliers")
        },
        "validation": ocr_result["structured_data"].get("validation_status", {}),
        "raw_data": {
            "corrected_text": ocr_result.get("corrected_text", "")[:500] + "..." if ocr_result.get("corrected_text") and len(ocr_result.get("corrected_text", "")) > 500 else ocr_result.get("corrected_text", "")
        }
    }

def calculate_overall_confidence(ocr_result: Dict[str, Any]) -> float:
    """Calculer un score de confiance global"""
    confidence_scores = ocr_result["structured_data"].get("confidence_scores", {})
    if not confidence_scores:
        return 0.0
    
    scores = [score for score in confidence_scores.values() if score > 0]
    if not scores:
        return 0.0
    
    return round(sum(scores) / len(scores), 2)

# Dictionnaire de correction pour les erreurs OCR courantes
OCR_CORRECTIONS = {
    # Corrections générales
    "8ENIN": "BENIN", "8EN1N": "BENIN", "BEN1N": "BENIN",
    "SENEGAL": "SENEGAL", "SENEGAL": "SENEGAL",
    "COTE D'IVOIRE": "COTE D'IVOIRE", "COTE D'1VOIRE": "COTE D'IVOIRE",
    "N1GER": "NIGER", "MAL1": "MALI",
    
    # Corrections de caractères
    "0": "O", "1": "I", "5": "S", "8": "B", "2": "Z",
    "|": "I", "€": "C", "£": "E", "§": "S",
    
    # Corrections de noms
    "M0HAMED": "MOHAMED", "M0HAMAD": "MOHAMAD",
    "J0SEPH": "JOSEPH", "J0HN": "JOHN",
    "FRANCO1S": "FRANCOIS", "FRANCO1S": "FRANCOIS"
}

# Mots-clés pour la détection du type de document
DOCUMENT_KEYWORDS = {
    "CNI": ["carte nationale", "national identity", "cni", "identity card", "carte d'identité"],
    "PASSEPORT": ["passeport", "passport", "numéro passeport", "passport number"],
    "EXTR_NAISSANCE": ["extrait naissance", "birth certificate", "acte naissance", "certificat naissance"],
    "DIPLOME": ["diplôme", "diploma", "certificat", "certificate", "baccalaureat", "baccalauréat"],
    "PERMIS": ["permis conduire", "driving license", "permis de conduire"],
    "CARTE_SEJOUR": ["carte séjour", "residence permit", "titre séjour"]
}

# Patterns regex pour l'extraction structurée
PATTERNS = {
    "nom": [r"(?i)nom[:\s]*([A-ZÀ-ÿ\- ]+)", r"(?i)name[:\s]*([A-ZÀ-ÿ\- ]+)"],
    "prenom": [r"(?i)prenom[:\s]*([A-ZÀ-ÿ\- ]+)", r"(?i)first name[:\s]*([A-ZÀ-ÿ\- ]+)"],
    "date_naissance": [
        r"(?i)date.*naissance[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})",
        r"(?i)birth.*date[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})"
    ],
    "lieu_naissance": [r"(?i)lieu.*naissance[:\s]*([A-ZÀ-ÿ\- ,]+)", r"(?i)birth.*place[:\s]*([A-ZÀ-ÿ\- ,]+)"],
    "numero_document": [
        r"(?i)numéro[:\s]*([A-Z0-9\-]+)",
        r"(?i)number[:\s]*([A-Z0-9\-]+)",
        r"[A-Z]{2}[\- ]?[A-Z0-9]{6,12}"
    ],
    "pays": [r"(?i)pays[:\s]*([A-ZÀ-ÿ\- ]+)", r"(?i)country[:\s]*([A-ZÀ-ÿ\- ]+)"]
}

def detect_language(text: str) -> str:
    """Détecter la langue du texte"""
    try:
        lang = detect(text)
        return lang
    except LangDetectException:
        return "fr"  # Par défaut français

def apply_ocr_corrections(text: str) -> str:
    """Appliquer des corrections intelligentes au texte OCR"""
    # for error, correction in OCR_CORRECTIONS.items():
    #     text = text.replace(error, correction)
    
    # # Correction des dates mal reconnues - VERSION CORRIGÉE
    # text = re.sub(r'(\d{1,2})[Oo](\d{1,2})', lambda m: f"{m.group(1)}0{m.group(2)}", text)
    # text = re.sub(r'(\d{1,2})[lI](\d{1,2})', lambda m: f"{m.group(1)}1{m.group(2)}", text)
    
    return text

def detect_document_type(text: str) -> str:
    """Détecter automatiquement le type de document"""
    text_lower = text.lower()
    
    for doc_type, keywords in DOCUMENT_KEYWORDS.items():
        if any(keyword in text_lower for keyword in keywords):
            return doc_type
    
    # Détection par patterns spécifiques
    if re.search(r'CNI|CARTE.*IDENTITE', text, re.IGNORECASE):
        return "CNI"
    elif re.search(r'PASSEPORT|PASSPORT', text, re.IGNORECASE):
        return "PASSEPORT"
    elif re.search(r'EXTR.*NAISS|BIRTH', text, re.IGNORECASE):
        return "EXTR_NAISSANCE"
    
    return "AUTRE"

def extract_structured_data(text: str, lang: str = "fr") -> Dict[str, Any]:
    """Extraire des données structurées avec NLP et regex"""
    structured_data = {
        "nom": None,
        "prenom": None,
        "date_naissance": None,
        "lieu_naissance": None,
        "numero_document": None,
        "pays": None,
        "adresse": None,
        "sexe": None
    }
    
    # Extraction avec regex
    for field, patterns in PATTERNS.items():
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                structured_data[field] = match.group(1).strip()
                break
    
    # Extraction avancée avec spaCy si disponible
    if lang == "fr" and nlp_fr:
        doc = nlp_fr(text)
        for ent in doc.ents:
            if ent.label_ == "PER" and not structured_data["nom"]:
                # Tentative de séparation nom/prénom
                parts = ent.text.split()
                if len(parts) >= 2:
                    structured_data["prenom"] = " ".join(parts[:-1])
                    structured_data["nom"] = parts[-1]
            
            elif ent.label_ == "DATE" and not structured_data["date_naissance"]:
                if re.match(r'\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4}', ent.text):
                    structured_data["date_naissance"] = ent.text
            
            elif ent.label_ == "LOC" and not structured_data["lieu_naissance"]:
                structured_data["lieu_naissance"] = ent.text
    
    return structured_data

def preprocess_image(image):
    """Prétraitement avancé pour améliorer la qualité de l'image"""
    # Conversion en niveaux de gris
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Redimensionnement
    gray = cv2.resize(gray, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
    
    # Dénosing
    gray = cv2.fastNlMeansDenoising(gray)
    
    # Seuillage adaptatif
    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                 cv2.THRESH_BINARY, 11, 2)
    
    # Morphologie pour améliorer le texte
    kernel = np.ones((1, 1), np.uint8)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    
    return thresh

def extract_text_with_ocr(image_bytes: bytes, lang: str = "fra+eng") -> Dict[str, Any]:
    """Extraction OCR multi-langue"""
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        return {"error": "Impossible de lire l'image"}

    # Prétraitement
    processed = preprocess_image(img)
    
    # OCR avec plusieurs langues
    custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÀÂÇÉÈÊËÎÏÔÙÛÜŸàâçéèêëîïôùûüÿ-/. '
    text = pytesseract.image_to_string(processed, lang=lang, config=custom_config)
    
    # Corrections intelligentes
    corrected_text = apply_ocr_corrections(text)
    
    # Détection de la langue
    detected_lang = detect_language(corrected_text)
    
    # Détection du type de document
    doc_type = detect_document_type(corrected_text)
    
    # Extraction structurée
    structured_data = extract_structured_data_advanced(corrected_text)
    
    # Génération de l'export JSON
    export_json = generate_export_json({
        "document_type": doc_type,
        "detected_language": detected_lang,
        "corrected_text": corrected_text,
        "structured_data": structured_data
    })
    
    return export_json

# Fonction utilitaire pour tester avec des fichiers locaux
def test_ocr_with_file(file_path: str):
    """Tester l'OCR avec un fichier image local"""
    with open(file_path, 'rb') as f:
        image_bytes = f.read()
    
    result = extract_text_with_ocr(image_bytes)
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    # Exemple d'utilisation
    test_ocr_with_file("exemple_cni.jpg")