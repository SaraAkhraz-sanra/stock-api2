from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
import models
import random
from faker import Faker

# Activation de la bibliothèque Faker configurée pour générer des mots en français
fake = Faker('fr_FR')
def seed_database():
    print("Executing seed_database: starting table drops and recreations")
    # Suppression complète et recréation de toutes les tables définies dans l'ORM
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    # Ouverture d'une session locale dédiée à l'injection des données factices
    db: Session = SessionLocal()
    print("Executing seed_database: generating 100 products and stock logs via Faker")
    # Liste de catégories de base pour composer des noms de produits réalistes
    categories = [
        "Lait", "Café", "Chocolat", "Jus", "Biscuit", "Fromage", "Eau", "Yaourt",
        "Farine", "Huile", "Sucre", "Thé", "Pâtes", "Riz", "Beurre", "Miel"
    ]
    # Boucle d'insertion pour injecter exactement 100 enregistrements cohérents
    for i in range(100):
        # Génération d'un nom unique composé d'une catégorie et d'un mot aléatoire capitalisé
        nom_produit = f"{random.choice(categories)} {fake.unique.word().capitalize()}" 
        # Génération d' un prix décimal aléatoire compris entre 5.0 et 150.0 DH arrondi à 2 décimales
        prix_produit = round(random.uniform(5.0, 150.0), 2)
        # Génération d'une quantité entière aléatoire comprise entre 10 et 100 unités
        quantite_stock = random.randint(10, 100)
        # Instanciation du modèle Product avec les attributs générés
        nouveau_produit = models.Product(name=nom_produit, price=prix_produit)
        db.add(nouveau_produit)
        # Synchronisation immédiate avec Oracle pour générer et récupérer l'ID unique du produit (id)
        db.flush()  
        # Instanciation du modèle Stock relié au produit précédent grâce à l'attribut product_id
        nouveau_stock = models.Stock(product_id=nouveau_produit.id, quantite=quantite_stock, magasin="Principal")
        db.add(nouveau_stock)
    # Validation permanente de l'ensemble de la transaction dans la base Oracle
    db.commit()
    # Fermeture sécurisée de la session d'écriture
    db.close()
    print("Success: database successfully filled with 100 products and stock records")

if __name__ == "__main__":
    # Point d'entrée principal qui exécute la fonction de peuplement lors du lancement direct du script
    seed_database()