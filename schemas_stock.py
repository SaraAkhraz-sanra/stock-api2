from pydantic import BaseModel, Field

# =================================================================
# SCHÉMAS DE VALIDATION POUR LES STOCKS (INVENTAIRE)
# =================================================================

class StockUpdate(BaseModel):
    """
    Schéma utilisé pour l'allocation ou la mise à jour d'un stock.
    """
    quantite: int = Field(ge=0, description="La quantité en stock doit être supérieure ou égale à zéro")
    magasin: str = "Principal"

class StockResponse(BaseModel):
    """
    Schéma de retour complet représentant l'état d'un stock.
    """
    id: int
    product_id: int
    quantite: int
    magasin: str
    seuil_alerte: int  # Intégration du seuil d'alerte pour l'affichage complet

    model_config = {"from_attributes": True}


# =================================================================
# SCHÉMAS DE VALIDATION POUR LES PRODUITS (PRODUCTS)
# =================================================================

class ProductBase(BaseModel):
    """
    Propriétés communes de base pour la gestion des produits.
    """
    name: str
    price: float = Field(gt=0, description="Le prix du produit doit être strictement supérieur à 0 DH")

class ProductCreate(ProductBase):
    """
    Schéma utilisé pour la création d'un produit (hérite des champs de base).
    """
    pass

class ProductResponse(ProductBase):
    """
    Schéma de retour final pour un produit avec l'historique de ses stocks liés.
    """
    id: int
    stocks: list[StockResponse] = []

    model_config = {"from_attributes": True}