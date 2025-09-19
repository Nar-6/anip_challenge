from deepface import DeepFace
from tempfile import NamedTemporaryFile
import os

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
        
        tmp2 = NamedTemporaryFile(suffix=".jpg", delete=False)
        tmp2.write(img2_bytes)
        tmp2.close()  # important !

        result = DeepFace.verify(
            img1_path=tmp1.name,
            img2_path=tmp2.name,
            model_name="VGG-Face",
            detector_backend="opencv"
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
        result = DeepFace.analyze(img_path=tmp.name, actions=["age", "gender"], enforce_detection=True)
        os.remove(tmp.name)
        return {
            "age": result[0].get("age"),
            "gender": result[0].get("dominant_gender")
        }

    except Exception as e:
        return {"error": str(e)}