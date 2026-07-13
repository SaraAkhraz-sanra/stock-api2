import pytest
from fastapi.testclient import TestClient
from main import app
from database import SessionLocal
import crud
import schemas_stock

client = TestClient(app)

def test_get_alertes_status_code():
    """
    Test 1: Vérifier que l'endpoint /alertes répond correctement (Code 200)
    """
    response = client.get("/alertes")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_quantite_negative_bloquage():
    """
    Test 2: Tester le blocage automatique d'une quantité négative dans la couche CRUD
    """
    # 1. Initialisation de l'objet de test avec une quantité négative restrictive
    fake_data = schemas_stock.StockUpdate.model_construct(quantite=-5, magasin="Principal")
    
    # 2. Ouverture d'une session de base de données Oracle isolée
    db = SessionLocal()
    
    try:
        # 3. Vérification que la couche CRUD lève bien une exception pour quantité invalide
        with pytest.raises(Exception) as exc_info:
            crud.create_stock(db=db, product_id=1, stock_data=fake_data)
        
        # 4. Validation du code statut 400 Bad Request et du message d'erreur associé
        assert hasattr(exc_info.value, "status_code")
        assert exc_info.value.status_code == 400
        assert "La quantité en stock ne peut pas être négative" in exc_info.value.detail
        
    finally:
        db.close()  # Fermeture propre de la session pour libérer les ressources Oracle

def test_get_alertes_filtre_magasin():
    """
    Test 3: Vérifier que le filtrage par magasin sur l'endpoint /alertes est fonctionnel (Code 200)
    """
    response = client.get("/alertes?magasin=Principal")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_alertes_magasin_vide():
    """
    Test 4: Vérifier que le système gère proprement un filtre avec un magasin inexistant (Retourne une liste vide)
    """
    response = client.get("/alertes?magasin=MagasinInexistant")
    assert response.status_code == 200
    assert response.json() == []