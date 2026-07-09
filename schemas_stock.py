# schemas_stock.py
from pydantic import BaseModel, Field

# Schémas de validation pour les données d'inventaire (Stock)

class StockUpdate(BaseModel):
    # Validation pour s'assurer que la quantité en stock reste supérieure ou égale à zéro
    quantite: int = Field(ge=0, description="La quantité ne peut pas être négative")
    # Nom de l'entrepôt physique par défaut
    magasin: str = "Principal"

class StockResponse(BaseModel):
    # Attributs renvoyés lors de l'affichage d'un enregistrement de stock
    id: int
    product_id: int
    quantite: int
    magasin: str

    # Configuration Pydantic v2 pour la sérialisation automatique depuis l'ORM SQLAlchemy
    model_config = {"from_attributes": True}


# Schémas de validation pour les données de produits (Products)

class ProductBase(BaseModel):
    # Propriétés communes de base pour la gestion des produits
    name: str
    # Validation stricte du prix pour rejeter les valeurs négatives ou nulles
    price: float = Field(gt=0, description="Le prix doit être strictement supérieur à 0")

class ProductCreate(ProductBase):
    # Schéma utilisé pour l'insertion de nouveaux produits (hérite des champs de base)
    pass

class ProductResponse(ProductBase):
    # Schéma final retourné par l'API contenant l'ID généré et la liste des stocks associés
    id: int
    stocks: list[StockResponse] = []

    # Configuration requise pour mapper les données de l'ORM vers le format JSON de sortie
    model_config = {"from_attributes": True}