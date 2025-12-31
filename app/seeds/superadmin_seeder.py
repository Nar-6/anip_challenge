import sys
from sqlalchemy.orm import Session
from app.database import get_db, SessionLocal
from app.services.auth import AuthService
from app.models.auth import UserCreate, User

def create_superadmin():
    """Crée un utilisateur superadmin par défaut"""
    db: Session = SessionLocal()
    
    try:
        auth_service = AuthService(db)
        
        # Vérifier si le superadmin existe déjà
        existing_superadmin = db.query(User).filter(User.email == "superadmin@anip.com").first()
        if existing_superadmin:
            print("SuperAdmin existe déjà")
            return
        
        # Créer le superadmin
        superadmin_data = UserCreate(
            email="superadmin@anip.com",
            password="SuperAdmin123!",  # Mot de passe fort
            full_name="Super Administrateur"
        )
        
        user = auth_service.register_user(superadmin_data)
        
        # Marquer comme superadmin
        user.is_superuser = True
        db.commit()
        
        print("SuperAdmin créé avec succès!")
        print(f"Email: {user.email}")
        print(f"Mot de passe: SuperAdmin123!")  # À changer après la première connexion
        
    except Exception as e:
        print(f"Erreur lors de la création du SuperAdmin: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_superadmin()