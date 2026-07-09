from sqlalchemy import Column, Integer, String, Float, ForeignKey, Sequence
from sqlalchemy.orm import relationship
from database import Base

# Définition de la classe modèle pour la table des produits (products)
class Product(Base):
    # Nom exact de la table créée à l'intérieur de la base de données Oracle
    __tablename__ = "products"

    # Configuration de la clé primaire numérique liée à la séquence native Oracle pour l'auto-incrémentation
    id = Column(Integer, Sequence('product_id_seq'), primary_key=True, autoincrement=True)
    # Attribut pour stocker le nom du produit (Chaîne de caractères obligatoire de maximum 100 caractères)
    name = Column(String(100), nullable=False)
    # Attribut pour stocker le prix du produit (Nombre décimal obligatoire)
    price = Column(Float, nullable=False)
    
    seuil_alerte = Column(Integer, default=10, nullable=False)
    # Définition de la relation bidirectionnelle avec le modèle Stock (Suppression en cascade activée)
    stocks = relationship("Stock", back_populates="product", cascade="all, delete-orphan")

# Définition de la classe modèle pour la table de l'inventaire (stock)
class Stock(Base):
    # Nom exact de la table créée à l'intérieur de la base de données Oracle
    __tablename__ = "stock"

    # Configuration de la clé primaire numérique liée à la séquence de stock pour l'auto-incrémentation
    id = Column(Integer, Sequence('stock_id_seq'), primary_key=True, autoincrement=True)
    # Configuration de la clé étrangère (FK) pointant de manière obligatoire vers l'ID unique de la table products
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    # Attribut pour stocker la quantité disponible en magasin (Entier initialisé par défaut à 0)
    quantite = Column(Integer, default=0)
    # Attribut pour stocker le nom de l'entrepôt physique (Valeur par défaut fixée à 'Principal')
    magasin = Column(String(50), default="Principal")

    # Définition de la relation inverse pointant directement vers l'objet Product correspondant
    product = relationship("Product", back_populates="stocks")