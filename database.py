import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Chargement automatique des variables d'environnement depuis le fichier .env
load_dotenv()

# Récupération sécurisée des identifiants de connexion Oracle
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_SERVICE = os.getenv("DB_SERVICE")

# Construction dynamique de l'URL de connexion officielle pour Oracle Database
DATABASE_URL = f"oracle+oracledb://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/?service_name={DB_SERVICE}"

# Initialisation du moteur de connexion (Engine) avec gestion du mode d'administration (SYSDBA)
engine = create_engine(
    DATABASE_URL,
    connect_args={"mode": "sysdba"} if DB_USER and DB_USER.lower() == "sys" else {}
)

# Configuration du générateur de sessions pour les transactions avec la base de données
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Création de la classe de base ORM (Utilisation de la nouvelle syntaxe SQLAlchemy 2.0)
Base = declarative_base()

def get_db():
    """
    Dépendance FastAPI pour injecter proprement la session de base de données 
    dans les routes, assurant une fermeture automatique après exécution.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()