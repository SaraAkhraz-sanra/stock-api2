import io
import pandas as pd
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
import crud  # Importation de la couche CRUD
import models
import schemas_stock
from database import engine, get_db

# Configuration globale de l'application FastAPI
app = FastAPI(
    title="Stock Management API (Oracle Database)",
    description="API Professionnelle pour la gestion de stock, validée par Pydantic et connectée à Oracle 21c.",
    version="1.0.0"
)

# Route pour la racine (/)
@app.get("/", tags=["General"], summary="Message de bienvenue")
def read_root():
    return {"message": "Bienvenue dans l'API de Gestion de Stock avec Oracle"}

# Route POST : Ajouter un nouveau produit
@app.post("/products/", response_model=schemas_stock.ProductResponse, 
          status_code=status.HTTP_201_CREATED, tags=["Gestion des Produits"], summary="Ajouter un nouveau produit")
def add_product(product: schemas_stock.ProductCreate, db: Session = Depends(get_db)):
    return crud.create_product(db=db, product=product)
#fffffffffff
# Route GET : Lister tous les produits
@app.get("/products/", response_model=list[schemas_stock.ProductResponse], tags=["Gestion des Produits"], summary="Lister tous les produits")
def read_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_products(db=db, skip=skip, limit=limit)

# Route PUT : Modifier un produit existant
@app.put("/products/{product_id}", response_model=schemas_stock.ProductResponse, tags=["Gestion des Produits"], summary="Modifier un produit existant")
def modify_product(product_id: int, product_data: schemas_stock.ProductCreate, db: Session = Depends(get_db)):
    updated_product = crud.update_product(db=db, product_id=product_id, product_data=product_data)
    if not updated_product:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return updated_product

# Route DELETE : Supprimer un produit par son ID
@app.delete("/products/{product_id}", tags=["Gestion des Produits"], summary="Supprimer un produit par son ID")
def remove_product(product_id: int, db: Session = Depends(get_db)):
    success = crud.delete_product(db=db, product_id=product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return {"message": "Produit supprimé avec succès"}

# Route d'exportation Excel
@app.get("/products/export/excel", tags=["Gestion des Produits"], summary="Exporter la liste des produits en Excel")
def export_products_excel(db: Session = Depends(get_db)):
    products = db.query(models.Product).all()
    data = []
    
    for p in products:
        data.append({
            "ID du Produit": p.id,
            "Nom du Produit": p.name,
            "Prix (DH)": p.price
        })
        
    df = pd.DataFrame(data)
    output = io.BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Produits')
        worksheet = writer.sheets['Produits']    
        for col in worksheet.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = worksheet.cell(row=1, column=col[0].column).column_letter
            worksheet.column_dimensions[col_letter].width = max(max_len + 3, 12)       
            
    output.seek(0)
    return StreamingResponse(
        output, 
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={"Content-Disposition": "attachment; filename=liste_produits.xlsx"}
    )

# Route POST de Stock : Allouer du stock à un produit
@app.post("/stock/{product_id}", response_model=schemas_stock.StockResponse, tags=["Gestion du Stock"], summary="Ajouter du stock pour un produit")
def add_stock(product_id: int, stock_data: schemas_stock.StockUpdate, db: Session = Depends(get_db)):
    product = crud.get_product(db, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return crud.create_stock(db=db, product_id=product_id, stock_data=stock_data)

# Route GET de Stock : Afficher l'état global du stock
@app.get("/stock/", response_model=list[schemas_stock.StockResponse], tags=["Gestion du Stock"], summary="Afficher l'état global du stock")
def read_stocks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_stocks(db=db, skip=skip, limit=limit)

# Route de Maintenance : Réinitialiser la base de données Oracle
@app.get("/recreate-db-fixed/", tags=["Maintenance Database"], summary="Réinitialiser les tables Oracle avec Séquences")
def recreate_db_fixed(db: Session = Depends(get_db)):
    try:
        db.execute(text("DROP TABLE stock CASCADE CONSTRAINTS"))
        db.execute(text("DROP TABLE products CASCADE CONSTRAINTS"))
    except Exception:
        pass

    try:
        db.execute(text("CREATE SEQUENCE product_id_seq START WITH 1 INCREMENT BY 1"))
        db.execute(text("CREATE SEQUENCE stock_id_seq START WITH 1 INCREMENT BY 1"))
    except Exception:
        pass

    db.execute(text("""
        CREATE TABLE products (
            id NUMBER PRIMARY KEY,
            name VARCHAR2(100) NOT NULL,
            price NUMBER(10, 2) NOT NULL
        )
    """))
    
    db.execute(text("""
        CREATE TABLE stock (
            id NUMBER PRIMARY KEY,
            product_id NUMBER NOT NULL,
            quantite NUMBER DEFAULT 0,
            magasin VARCHAR2(50) DEFAULT 'Principal',
            CONSTRAINT fk_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    """))
    
    db.commit()
    return {"status": "La base de données Oracle a été réinitialisée avec succès à 100%."}

# Route GET : Récupérer en temps réel les produits sous le seuil d'alerte
@app.get("/alertes", tags=["Gestion du Stock"], summary="Obtenir les produits en alerte de stock")
def read_alertes(magasin: str = None, db: Session = Depends(get_db)):
    """
    Récupère la liste des produits dont la quantité globale ou par magasin est inférieure ou égale au seuil d'alerte.
    """
    return crud.get_stocks_en_alerte(db, magasin=magasin)