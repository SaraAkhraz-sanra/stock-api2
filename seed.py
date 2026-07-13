import random
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
import models
from faker import Faker

# Activation de la bibliothèque Faker configurée pour générer des mots en français
fake = Faker('fr_FR')

def seed_database():
    """
    Vide la base de données Oracle, recrée la structure ORM propre 
    et injecte 100 produits réalistes associés à leur état de stock.
    """
    # Suppression complète et recréation de toutes les tables définies dans l'ORM
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    # Ouverture d'une session locale dédiée à l'injection des données factices
    db: Session = SessionLocal()
    
    # Liste de catégories de base pour composer des noms de produits réalistes
    categories = [
        "Lait", "Café", "Chocolat", "Jus", "Biscuit", "Fromage", "Eau", "Yaourt",
        "Farine", "Huile", "Sucre", "Thé", "Pâtes", "Riz", "Beurre", "Miel"
    ]
    
    try:
        # Boucle d'insertion pour injecter exactement 100 enregistrements cohérents
        for i in range(100):
            nom_produit = f"{random.choice(categories)} {fake.unique.word().capitalize()}" 
            prix_produit = round(random.uniform(5.0, 150.0), 2)
            quantite_stock = random.randint(10, 100)
            
            # Instanciation du modèle Product avec les attributs générés
            nouveau_produit = models.Product(name=nom_produit, price=prix_produit)
            db.add(nouveau_produit)
            
            # Synchronisation immédiate pour récupérer l'ID unique généré par Oracle
            db.flush()  
            
            # Instanciation du modèle Stock relié au produit avec intégration du seuil d'alerte
            nouveau_stock = models.Stock(
                product_id=nouveau_produit.id, 
                quantite=quantite_stock, 
                magasin="Principal",
                seuil_alerte=10  # Cohérence avec la valeur par défaut choisie en Semaine 3
            )
            db.add(nouveau_stock)
            
        # Validation permanente de l'ensemble de la transaction dans la base Oracle
        db.commit()
        print("Succès : La base de données Oracle a été peuplée avec 100 produits et stocks.")
        
    except Exception as e:
        db.rollback()
        print(format(f"Erreur lors du peuplement de la base de données : {e}"))
    finally:
        db.close()  # Fermeture sécurisée de la session

if __name__ == "__main__":
    seed_database()