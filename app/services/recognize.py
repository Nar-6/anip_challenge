from deepface import DeepFace
from tempfile import NamedTemporaryFile
import os
import cv2
import numpy as np

def compare_faces(img1_bytes: bytes, img2_bytes: bytes) -> dict:
    """
    Compare deux images envoyées en bytes via FastAPI.
    Renvoie un dict avec verified, distance, similarity, threshold.
    """
    try:
        # Convertir bytes en images temporaires pour DeepFace
        tmp1 = NamedTemporaryFile(suffix=".jpg", delete=False)
        tmp1.write(img1_bytes)
        tmp1.close()  # important !
        print("ttttttttttttttttttttttt")
        print(tmp1.name)
        
        tmp2 = NamedTemporaryFile(suffix=".jpg", delete=False)
        tmp2.write(img2_bytes)
        tmp2.close()  # important !

        result = DeepFace.verify(
            img1_path=tmp1.name,
            img2_path=tmp2.name,
            model_name="VGG-Face",
            detector_backend="retinaface",  # plus robuste
            enforce_detection=True,
        )

        os.remove(tmp1.name)
        os.remove(tmp2.name)

        return {
            "verified": result["verified"],
            "distance": result["distance"],
            "similarity": (1 - result["distance"]) * 100,
            "threshold": result["threshold"]
        }

    except Exception as e:
        return {"error": str(e)}


def estimate_age(img_bytes: bytes) -> dict:
    """
    Estimation de l'âge à partir d'une image envoyée en bytes via FastAPI.
    """
    try:
        tmp = NamedTemporaryFile(suffix=".jpg", delete=False)
        tmp.write(img_bytes)
        tmp.close()  # important !

        # DeepFace analyse avec plusieurs attributs, ici on ne récupère que l'âge
        result = DeepFace.analyze(img_path=tmp.name, actions=["age", "gender"], detector_backend='retinaface', enforce_detection=True)
        os.remove(tmp.name)
        return {
            "age": result[0].get("age"),
            "gender": result[0].get("dominant_gender")
        }

    except Exception as e:
        return {"error": str(e)}
    

def anti_spoofing(img_bytes: bytes) -> dict:
    """
    Détection anti-spoofing basique.
    Vérifie si l'image semble être une vraie photo (vs photo imprimée/écran).
    Retourne un score de "realness".
    """
    try:
        # Charger l'image depuis les bytes
        np_arr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        if img is None:
            return {"error": "Impossible de charger l'image."}

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 1️⃣ Variance de Laplacian → mesure de netteté
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()

        # 2️⃣ Histogramme → mesure de contraste
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        hist_var = np.var(hist)

        # 3️⃣ Score final
        score = (laplacian_var / 1000) + (hist_var / 100000)  
        score = min(score, 1.0)  # normaliser entre 0 et 1

        return { 
         "real": score > 0.5, # seuil arbitraire 
         "score": float(score), 
         "laplacian_var": float(laplacian_var), 
         "hist_var": float(hist_var) 
        }

    except Exception as e:
        return {"error": str(e)}
