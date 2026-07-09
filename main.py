# main.py
import io
import pandas as pd
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi.responses import StreamingResponse

import models
import crud
import schemas_stock
from database import engine, get_db

# Création et configuration globale de l'application FastAPI (Titre et Description)
app = FastAPI(
    title="Stock Management API (Oracle Database)",
    description="API Professionnelle pour la gestion de stock, validée par Pydantic et connectée à Oracle 21c.",
    version="1.0.0"
)

# Route pour la racine (/) : Renvoie un message simple pour vérifier que l'API fonctionne
@app.get("/", tags=["General"], summary="Message de bienvenue")
def read_root():
    print("Executing read_root: sending welcome message")
    return {"message": "Bienvenue dans l'API de Gestion de Stock avec Oracle"}

# Route POST : Reçoit les données du produit, les valide et les insère dans Oracle via le fichier CRUD
@app.post("/products/", response_model=schemas_stock.ProductResponse, 
          status_code=status.HTTP_201_CREATED, tags=["Gestion des Produits"], summary="Ajouter un nouveau produit")
def add_product(product: schemas_stock.ProductCreate, db: Session = Depends(get_db)):
    print("Executing add_product: sending data to CRUD layer")
    return crud.create_product(db=db, product=product)

# Route GET : Récupère la liste complète des produits stockés dans Oracle avec un système de pagination (skip, limit)
@app.get("/products/", response_model=list[schemas_stock.ProductResponse], tags=["Gestion des Produits"], summary="Lister tous les produits")
def read_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    print("Executing read_products: fetching products from database")
    return crud.get_products(db=db, skip=skip, limit=limit)

# Route PUT : Recherche un produit spécifique grâce à son ID numérique unique, puis modifie ses valeurs dans la base
@app.put("/products/{product_id}", response_model=schemas_stock.ProductResponse, tags=["Gestion des Produits"], summary="Modifier un produit existant")
def modify_product(product_id: int, product_data: schemas_stock.ProductCreate, db: Session = Depends(get_db)):
    print("Executing modify_product: searching product by numeric ID")
    updated_product = crud.update_product(db=db, product_id=product_id, product_data=product_data)
    # Si le produit n'existe pas dans la base de données, on renvoie une erreur 404 (Not Found)
    if not updated_product:
        print("Error: product not found in database")
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    print("Success: product updated successfully")
    return updated_product

# Route DELETE : Supprime définitivement un produit de la base de données Oracle en utilisant son ID numérique unique
@app.delete("/products/{product_id}", tags=["Gestion des Produits"], summary="Supprimer un produit par son ID")
def remove_product(product_id: int, db: Session = Depends(get_db)):
    print("Executing remove_product: deleting product by numeric ID")
    success = crud.delete_product(db=db, product_id=product_id)
    # Si l'ID fourni n'existe pas dans la table, on lève une exception 404
    if not success:
        print("Error: product not found in database")
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    print("Success: product deleted successfully")
    return {"message": "Produit supprimé avec succès"}

# Route d'exportation : Transforme les lignes de la base de données Oracle en un fichier Excel téléchargeable
@app.get("/products/export/excel", tags=["Gestion des Produits"], summary="Exporter la liste des produits en Excel")
def export_products_excel(db: Session = Depends(get_db)):
    print("Executing export_products_excel: fetching all records from database")
    # Extraction de tous les enregistrements de la table Product via SQLAlchemy
    products = db.query(models.Product).all()
    data = []
    
    # Boucle d'organisation : On convertit chaque objet de la base de données en dictionnaire structuré
    for p in products:
        data.append({
            "ID du Produit": p.id,
            "Nom du Produit": p.name,
            "Prix (DH)": p.price
        })
    # Création d'un tableau structuré avec pandas (DataFrame) à partir de la liste de données
    df = pd.DataFrame(data)
    # Initialisation d'un espace de stockage binaire temporaire en mémoire RAM (io.BytesIO)
    output = io.BytesIO()
    # Utilisation de l'outil openpyxl pour écrire les données structurées dans le fichier Excel virtuel
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Produits')
        worksheet = writer.sheets['Produits']    
        # Algorithme automatique d'ajustement automatique de la largeur des colonnes selon la longueur du texte
        for col in worksheet.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = worksheet.cell(row=1, column=col[0].column).column_letter
            worksheet.column_dimensions[col_letter].width = max(max_len + 3, 12)       
    # Étape clé : Remise à zéro du curseur de lecture pour éviter d'envoyer un flux vide au navigateur
    output.seek(0)
    print("Success: binary stream ready for automatic browser file download")
    # Retourne le flux binaire directement sous forme de fichier Excel téléchargeable pour l'utilisateur
    return StreamingResponse(
        output, 
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={"Content-Disposition": "attachment; filename=liste_produits.xlsx"}
    )

# Route POST de Stock : Permet d'allouer une quantité de stock à un produit existant en ciblant son product_id
@app.post("/stock/{product_id}", response_model=schemas_stock.StockResponse, tags=["Gestion du Stock"], summary="Ajouter du stock pour un produit")
def add_stock(product_id: int, stock_data: schemas_stock.StockUpdate, db: Session = Depends(get_db)):
    print("Executing add_stock: checking if target product exists")
    # Vérification obligatoire : On s'assure que le produit cible existe bien avant de lui associer du stock
    product = crud.get_product(db, product_id=product_id)
    if not product:
        print("Error: product relation not found in database")
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    print("Success: inserting stock quantity records")
    return crud.create_stock(db=db, product_id=product_id, stock_data=stock_data)

# Route GET de Stock : Permet d'afficher l'état de l'inventaire global et les liaisons entre produits et quantités
@app.get("/stock/", response_model=list[schemas_stock.StockResponse], tags=["Gestion du Stock"], summary="Afficher l'état global du stock")
def read_stocks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    print("Executing read_stocks: fetching global inventory data")
    return crud.get_stocks(db=db, skip=skip, limit=limit)

# Route de Maintenance : Réinitialise proprement le schéma Oracle en utilisant des requêtes SQL natives
@app.get("/recreate-db-fixed/", tags=["Maintenance Database"], summary="Réinitialiser les tables Oracle avec Séquences Auto-incrémentées")
def recreate_db_fixed(db: Session = Depends(get_db)):
    print("Executing recreate_db_fixed: initializing manual table rebuild process")
    
    # Bloc Try/Except pour supprimer les anciennes tables (si elles existent) sans bloquer l'exécution
    try:
        # CASCADE CONSTRAINTS permet de supprimer les tables en cassant automatiquement les liaisons de clés étrangères
        db.execute(text("DROP TABLE stock CASCADE CONSTRAINTS"))
        db.execute(text("DROP TABLE products CASCADE CONSTRAINTS"))
    except Exception:
        print("Warning: old tables do not exist or cannot be dropped")
        pass

    # Bloc Try/Except pour créer de nouveaux générateurs de nombres séquentiels (Sequences Oracle)
    try:
        # Les séquences gèrent l'incrémentation automatique des IDs (1, 2, 3...) de manière totalement sécurisée
        db.execute(text("CREATE SEQUENCE product_id_seq START WITH 1 INCREMENT BY 1"))
        db.execute(text("CREATE SEQUENCE stock_id_seq START WITH 1 INCREMENT BY 1"))
    except Exception:
        print("Warning: sequence generators already exist")
        pass

    # Exécution SQL brute pour créer la table des produits avec ses types Oracle correspondants (NUMBER, VARCHAR2)
    db.execute(text("""
        CREATE TABLE products (
            id NUMBER PRIMARY KEY,
            name VARCHAR2(100) NOT NULL,
            price NUMBER(10, 2) NOT NULL
        )
    """))
    
    # Exécution SQL brute pour créer la table de stock liée à la table des produits via une clé étrangère (FK)
    db.execute(text("""
        CREATE TABLE stock (
            id NUMBER PRIMARY KEY,
            product_id NUMBER NOT NULL,
            quantite NUMBER DEFAULT 0,
            magasin VARCHAR2(50) DEFAULT 'Principal',
            CONSTRAINT fk_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    """))
    
    # Validation permanente des changements de structure dans la base de données Oracle (Commit)
    db.commit()
    print("Success: database schema successfully rebuilt with native sequence generators")
    return {"status": "La base de données Oracle a été réinitialisée avec succès à 100%."}