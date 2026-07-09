import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Chargement automatique des variables d'environnement depuis le fichier mkhfiy .env
load_dotenv()

# Récupération sécurisée des identifiants de connexion sans les afficher en clair f l-code
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_SERVICE = os.getenv("DB_SERVICE")

# Construction dynamique de l'URL de connexion officielle pour Oracle Database 21c
DATABASE_URL = f"oracle+oracledb://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/?service_name={DB_SERVICE}"

# Initialisation du moteur de connexion (Engine) en activant le mode d'administration requis (SYSDBA)
engine = create_engine(
    DATABASE_URL,
    connect_args={"mode": "sysdba"} if DB_USER.lower() == "sys" else {}
)

# Configuration de l'usine à sessions (SessionLocal) pour ouvrir les transactions avec Oracle
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Création de la classe de base standard (Base) dont héritent tous les modèles ORM de l'application
Base = declarative_base()

# Fonction de dépendance (get_db) pour ouvrir une session de base de données et la fermer après exécution
def get_db():
    print("Opening a new database connection session via get_db")
    db = SessionLocal()
    try:
        # Fournit la session active à la route API qui a fait la demande
        yield db
    finally:
        # Fermeture automatique et obligatoire de la session pour libérer la mémoire vive d'Oracle
        print("Closing the database connection session safely")
        db.close()