from sqlalchemy import Column, Integer, String, Float, ForeignKey, Sequence
from sqlalchemy.orm import relationship
from database import Base

# 1. Modèle pour la table des produits (products)
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, Sequence('product_id_seq'), primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    
    # Relation un-à-plusieurs avec la table Stock (Suppression en cascade activée)
    stocks = relationship("Stock", back_populates="product", cascade="all, delete-orphan")


# 2. Modèle pour la table de l'inventaire (stock)
class Stock(Base):
    __tablename__ = "stock"

    id = Column(Integer, Sequence('stock_id_seq'), primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    quantite = Column(Integer, default=0)
    magasin = Column(String(50), default="Principal")
    
    # Seuil critique d'alerte configuré par défaut à 10 unités pour la gestion du stock
    seuil_alerte = Column(Integer, default=10, nullable=False)

    # Relation inverse vers le modèle Product
    product = relationship("Product", back_populates="stocks")