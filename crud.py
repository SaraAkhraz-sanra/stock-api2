from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import HTTPException
import models
import schemas_stock

# =================================================================
# FONCTIONS POUR LES PRODUITS (PRODUCTS)
# =================================================================

def get_product(db: Session, product_id: int):
    """
    Récupérer un produit spécifique dans Oracle via son ID unique.
    """
    return db.query(models.Product).filter(models.Product.id == product_id).first()

def get_products(db: Session, skip: int = 0, limit: int = 100):
    """
    Récupérer la liste complète des produits avec pagination.
    """
    return db.query(models.Product).offset(skip).limit(limit).all()

def create_product(db: Session, product: schemas_stock.ProductCreate):
    """
    Créer et insérer un nouveau produit avec une séquence Oracle native.
    """
    new_id = db.execute(text("SELECT product_id_seq.NEXTVAL FROM dual")).scalar()
    db_product = models.Product(id=new_id, name=product.name, price=product.price)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(db: Session, product_id: int, product_data: schemas_stock.ProductCreate):
    """
    Modifier les informations d'un produit existant via son ID.
    """
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if db_product:
        db_product.name = product_data.name
        db_product.price = product_data.price
        db.commit()
        db.refresh(db_product)
        return db_product
    return None

def delete_product(db: Session, product_id: int):
    """
    Supprimer définitivement un produit de la base de données Oracle.
    """
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if db_product:
        db.delete(db_product)  # Correction de la syntaxe de suppression SQLAlchemy
        db.commit()
        return True
    return False


# =================================================================
# FONCTIONS POUR LE STOCK & MOTEUR D'ALERTES
# =================================================================

def get_stocks(db: Session, skip: int = 0, limit: int = 100):
    """
    Récupérer l'état global de l'inventaire.
    """
    return db.query(models.Stock).offset(skip).limit(limit).all()

def create_stock(db: Session, product_id: int, stock_data: schemas_stock.StockUpdate):
    """
    Créer ou associer une quantité de stock à un produit avec contrôle de robustesse.
    """
    # ROBUSTESSE : Blocage strict des quantités négatives
    if stock_data.quantite < 0:
        raise HTTPException(
            status_code=400, 
            detail="La quantité en stock ne peut pas être négative !"
        )
    
    db_stock = models.Stock(
        product_id=product_id, 
        quantite=stock_data.quantite, 
        magasin=stock_data.magasin
    )
    db.add(db_stock)
    db.commit()
    db.refresh(db_stock)
    return db_stock

def get_stocks_en_alerte(db: Session, magasin: str = None):
    """
    Moteur d'alertes : Filtre et extrait les stocks dont la quantité 
    est inférieure ou égale au seuil critique paramétré.
    """
    # Comparaison dynamique entre la quantité actuelle et le seuil d'alerte
    query = db.query(models.Stock).filter(models.Stock.quantite <= models.Stock.seuil_alerte)
    
    # Application du filtre optionnel par magasin
    if magasin is not None:
        query = query.filter(models.Stock.magasin == magasin)
        
    return query.all()