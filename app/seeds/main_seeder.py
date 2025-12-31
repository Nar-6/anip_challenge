from .superadmin_seeder import create_superadmin

def run_all_seeds():
    """Exécute tous les seeders"""
    print("Démarrage des seeders...")
    create_superadmin()
    print("Tous les seeders terminés!")

if __name__ == "__main__":
    run_all_seeds()