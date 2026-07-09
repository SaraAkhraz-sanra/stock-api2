# crud.py
import random
from sqlalchemy.orm import Session
from sqlalchemy import text
import models
import schemas_stock

#  FONCTIONS POUR LES PRODUITS (PRODUCTS)

# Récupérer un produit spécifique dans Oracle en utilisant son ID unique
def get_product(db: Session, product_id: int):
    print(f"CRUD: Fetching product with ID {product_id} from database")
    return db.query(models.Product).filter(models.Product.id == product_id).first()

# Récupérer la liste complète des produits avec un système de pagination (skip, limit)
def get_products(db: Session, skip: int = 0, limit: int = 100):
    print(f"CRUD: Fetching products list (skip={skip}, limit={limit})")
    return db.query(models.Product).offset(skip).limit(limit).all()

# Créer et insérer un nouveau produit dans la table Oracle
def create_product(db: Session, product: schemas_stock.ProductCreate):
    new_id = db.execute(text("SELECT product_id_seq.NEXTVAL FROM dual")).scalar()
    db_product = models.Product(id=new_id, name=product.name, price=product.price)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

# Modifier les informations (nom et prix) d'un produit existant via son ID
def update_product(db: Session, product_id: int, product_data: schemas_stock.ProductCreate):
    print(f"CRUD: Modifying product data for ID {product_id}")
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    
    # Si le produit existe, on met à jour ses attributs et on sauvegarde
    if db_product:
        db_product.name = product_data.name
        db_product.price = product_data.price
        db.commit()
        db.refresh(db_product)
        print("CRUD: Product changes saved and refreshed successfully")
        return db_product
    return None

# Supprimer définitivement un produit de la base de données Oracle
def delete_product(db: Session, product_id: int):
    print(f"CRUD: Attempting to delete product with ID {product_id}")
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    
    # Si le produit est trouvé, il est supprimé de la session puis validé en base
    if db_product:
        db.delete(db_product)
        db.commit()
        print("CRUD: Product deleted from Oracle successfully")
        return True
    return False

#  FONCTIONS POUR LE STOCK

# Récupérer l'état global de l'inventaire (quantités et magasins associés)
def get_stocks(db: Session, skip: int = 0, limit: int = 100):
    print(f"CRUD: Fetching stock logs (skip={skip}, limit={limit})")
    return db.query(models.Stock).offset(skip).limit(limit).all()

# Créer et associer une quantité de stock à un produit cible
def create_stock(db: Session, product_id: int, stock_data: schemas_stock.StockUpdate):
    print(f"CRUD: Creating new stock record for product ID {product_id}")
    
    # Instanciation du modèle Stock relié de manière logique à l'ID du produit
    db_stock = models.Stock(
        product_id=product_id, 
        quantite=stock_data.quantite, 
        magasin=stock_data.magasin
    )
    db.add(db_stock)
    db.commit()
    db.refresh(db_stock)
    print("CRUD: Stock record initialized and saved successfully")
    return db_stock