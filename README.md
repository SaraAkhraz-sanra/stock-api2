<div align="center">

#  Stock Management API

### API REST de gestion d'inventaire Retail avec moteur d'alertes en temps réel

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Oracle](https://img.shields.io/badge/Oracle-21c%20XE-F80000?style=for-the-badge&logo=oracle&logoColor=white)](https://www.oracle.com/database/technologies/appdev/xe.html)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=for-the-badge&logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)
[![Pytest](https://img.shields.io/badge/Tests-4%2F4%20passed-4CAF50?style=for-the-badge&logo=pytest&logoColor=white)](https://pytest.org/)
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](#-licence)

</div>

---

##  Sommaire

- [Présentation](#-présentation)
- [Points forts](#-points-forts)
- [Stack technique](#-stack-technique)
- [Architecture](#-architecture)
- [Modélisation des données](#-modélisation-des-données)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Guide d'utilisation](#-guide-dutilisation)
- [Endpoints de l'API](#-endpoints-de-lapi)
- [Tests automatisés](#-tests-automatisés)
- [Structure du projet](#-structure-du-projet)
- [Licence](#-licence)

---

##  Présentation

**Stock Management API** est une API REST professionnelle destinée à la gestion d'un inventaire retail. Elle couvre l'ensemble du cycle de vie d'un produit (création, consultation, modification, suppression), la gestion des quantités en stock par magasin, la génération de rapports Excel, ainsi qu'un **moteur d'alertes en temps réel** permettant d'identifier immédiatement les produits sous un seuil critique de rupture.

Le projet s'appuie sur une architecture en couches claire, une base de données **Oracle Database 21c Express Edition**, et une validation stricte des données à chaque niveau de la chaîne.

---

##  Points forts

| Atout | Description |
|---|---|
|  **Double validation** | Validation Pydantic (`422 Unprocessable Entity`) à l'entrée de l'API, complétée par une sécurité applicative dans la couche CRUD (`400 Bad Request`, message `"La quantité en stock ne peut pas être négative !"`) qui bloque toute quantité négative avant écriture en base |
|  **Moteur d'alertes** | Endpoint dédié `/alertes` retournant en temps réel les produits dont la quantité est inférieure ou égale à leur `seuil_alerte`, avec filtrage optionnel par magasin |
|  **Tests automatisés** | Suite de tests unitaires Pytest avec couverture des cas critiques (statuts HTTP, blocage des quantités négatives, filtrage) — **4/4 tests passés** |
|  **Séquences Oracle natives** | Auto-incrémentation gérée nativement par Oracle : `create_product` récupère l'identifiant via `product_id_seq.NEXTVAL` en SQL brut, garantissant une génération d'ID fiable, sans conflit, indépendante de l'ORM |
|  **Export Excel** | Génération de rapports `.xlsx` formatés à la volée (colonnes auto-ajustées) via `pandas` et `openpyxl`, diffusés directement en flux mémoire |

---

##  Stack technique

| Composant | Rôle |
|---|---|
| **FastAPI** | Framework web pour la définition des routes et la logique des endpoints |
| **SQLAlchemy** | ORM assurant le mapping objet-relationnel entre Python et Oracle |
| **oracledb** | Driver officiel pour l'exécution des requêtes SQL sur Oracle |
| **Oracle Database 21c XE** | Système de gestion de base de données relationnelle |
| **Pydantic v2** | Validation stricte des schémas d'entrée et de sortie |
| **Pandas / Openpyxl** | Génération des rapports d'export au format Excel |
| **Pytest** | Framework de tests unitaires et d'intégration |
| **Faker** | Génération de données de test réalistes (peuplement) |

---

##  Architecture

Le projet suit une architecture en couches, où chaque niveau a une responsabilité unique et clairement délimitée.

```mermaid
flowchart TD
    A[Client / Navigateur] -->|Requête HTTP| B[FastAPI - main.py]
    B -->|Appel fonction| C[Couche métier - crud.py]
    C -->|Objets Python| D[ORM SQLAlchemy - models.py]
    D -->|Requêtes SQL| E[Driver oracledb]
    E -->|Exécution| F[(Oracle Database 21c XE)]
    F -->|Résultat| E --> D --> C -->|Réponse JSON| B --> A
```

| Couche | Fichier | Responsabilité |
|---|---|---|
| Présentation | `main.py` | Définition des routes REST et validation des entrées/sorties |
| Métier | `crud.py` | Logique d'accès aux données et règles de gestion (ex. blocage des quantités négatives) |
| Persistance | `models.py` | Mapping ORM des tables `products` et `stock` |
| Validation | `schemas_stock.py` | Schémas Pydantic d'entrée et de sortie |
| Connexion | `database.py` | Configuration du moteur Oracle et gestion des sessions |
| Tests | `test_main.py` | Suite de tests automatisés Pytest |

---

##  Modélisation des données

```mermaid
erDiagram
    PRODUCTS ||--o{ STOCK : possede
    PRODUCTS {
        NUMBER id PK
        VARCHAR2 name
        NUMBER price
    }
    STOCK {
        NUMBER id PK
        NUMBER product_id FK
        NUMBER quantite
        VARCHAR2 magasin
        NUMBER seuil_alerte
    }
```

- **Relation** : un produit (`products`) peut posséder plusieurs lignes de stock (`stock`), une par magasin.
- **Suppression en cascade** : `ON DELETE CASCADE` garantit que la suppression d'un produit entraîne automatiquement celle de ses stocks associés.
- **Seuil d'alerte** : chaque ligne de stock possède un `seuil_alerte` (par défaut `10`), utilisé par le moteur d'alertes.

---

##  Aperçu du code — Couche métier (`crud.py`)

Extraits représentatifs illustrant les deux points forts de robustesse mentionnés plus haut.

**Création d'un produit via la séquence Oracle native :**

```python
def create_product(db: Session, product: schemas_stock.ProductCreate):
    new_id = db.execute(text("SELECT product_id_seq.NEXTVAL FROM dual")).scalar()
    db_product = models.Product(id=new_id, name=product.name, price=product.price)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product
```

**Blocage d'une quantité négative avant écriture en base :**

```python
def create_stock(db: Session, product_id: int, stock_data: schemas_stock.StockUpdate):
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
```

**Moteur d'alertes avec filtrage optionnel par magasin :**

```python
def get_stocks_en_alerte(db: Session, magasin: str = None):
    query = db.query(models.Stock).filter(models.Stock.quantite <= models.Stock.seuil_alerte)
    if magasin is not None:
        query = query.filter(models.Stock.magasin == magasin)
    return query.all()
```

---

##  Installation

### Prérequis

- Python 3.11 ou supérieur
- Oracle Database 21c Express Edition installé et démarré (service `XE`)
- `pip` à jour

### Étapes

```bash
# 1. Cloner le dépôt
git clone https://github.com/votre-utilisateur/stock-management-api.git
cd stock-management-api

# 2. Créer et activer un environnement virtuel
python -m venv venv

# Sur Windows
venv\Scripts\activate

# Sur Linux / macOS
source venv/bin/activate

# 3. Installer les dépendances
pip install fastapi uvicorn[standard] sqlalchemy oracledb pydantic pandas openpyxl faker pytest httpx
```

> Vous pouvez également figer les versions installées dans un fichier dédié :
> ```bash
> pip freeze > requirements.txt
> ```
> puis, pour une future installation :
> ```bash
> pip install -r requirements.txt
> ```

---

##  Configuration

Créez un fichier `.env` à la racine du projet afin de ne jamais exposer vos identifiants Oracle dans le code source :

```env
# .env
ORACLE_USER=sys
ORACLE_PASSWORD=votre_mot_de_passe
ORACLE_HOST=localhost
ORACLE_SERVICE_NAME=XE
ORACLE_MODE=sysdba
```

Puis chargez ces variables dans `database.py` à l'aide de `python-dotenv` :

```bash
pip install python-dotenv
```

```python
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = (
    f"oracle+oracledb://{os.getenv('ORACLE_USER')}:{os.getenv('ORACLE_PASSWORD')}"
    f"@{os.getenv('ORACLE_HOST')}/?service_name={os.getenv('ORACLE_SERVICE_NAME')}"
)
```

>  Pensez à ajouter `.env` à votre fichier `.gitignore` pour ne jamais versionner vos identifiants.

---

##  Guide d'utilisation

### 1. Initialiser la base de données Oracle

Au premier lancement (ou pour repartir d'une base propre), appelez l'endpoint de maintenance qui recrée les séquences et les tables :

```bash
# Une fois le serveur lancé (voir étape 3)
curl http://127.0.0.1:8000/recreate-db-fixed/
```

>  Cette opération supprime et recrée les tables `products` et `stock`. À utiliser uniquement en environnement de développement.

### 2. Peupler la base avec des données de test

```bash
python seed.py
```

Ce script génère 100 produits et leurs stocks associés via la bibliothèque Faker.

### 3. Lancer le serveur

```bash
uvicorn main:app --reload
```

Le serveur est accessible sur `http://127.0.0.1:8000`.

### 4. Explorer l'API via Swagger

FastAPI génère automatiquement une documentation interactive :

- **Swagger UI** : [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc** : [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

##  Endpoints de l'API

### Gestion des Produits

| Méthode | Route | Description | Codes de retour |
|---|---|---|---|
| `GET` | `/` | Message de bienvenue / vérification de l'état de l'API | `200` |
| `GET` | `/products/` | Lister tous les produits (pagination `skip`, `limit`) | `200` |
| `POST` | `/products/` | Créer un nouveau produit | `201`, `422` |
| `PUT` | `/products/{product_id}` | Modifier un produit existant | `200`, `404` |
| `DELETE` | `/products/{product_id}` | Supprimer un produit (cascade sur le stock) | `200`, `404` |
| `GET` | `/products/export/excel` | Exporter la liste des produits en fichier Excel | `200` |

### Gestion du Stock

| Méthode | Route | Description | Codes de retour |
|---|---|---|---|
| `POST` | `/stock/{product_id}` | Ajouter ou allouer du stock à un produit | `201`, `400`, `404` |
| `GET` | `/stock/` | Afficher l'état global du stock (pagination) | `200` |
| `GET` | `/alertes` | Lister les produits sous leur seuil d'alerte (filtrable par `magasin`) | `200` |

### Maintenance

| Méthode | Route | Description | Codes de retour |
|---|---|---|---|
| `GET` | `/recreate-db-fixed/` | Réinitialiser les tables Oracle et leurs séquences | `200` |

---

##  Tests automatisés

Le projet inclut une suite de tests unitaires Pytest couvrant les cas critiques du moteur d'alertes et de la validation métier.

### Exécuter les tests

```bash
pytest -v
```

### Résultat attendu

```
test_main.py::test_get_alertes_status_code            PASSED
test_main.py::test_quantite_negative_bloquage          PASSED
test_main.py::test_get_alertes_filtre_magasin          PASSED
test_main.py::test_get_alertes_magasin_vide             PASSED

======================== 4 passed in 0.42s ========================
```

### Détail de la couverture

| Test | Objectif |
|---|---|
| `test_get_alertes_status_code` | Vérifie que `/alertes` répond avec un code `200` et une liste JSON |
| `test_quantite_negative_bloquage` | Vérifie que la couche CRUD lève une exception `400` avec le message adéquat lorsqu'une quantité négative est fournie |
| `test_get_alertes_filtre_magasin` | Vérifie le bon fonctionnement du filtrage par magasin sur `/alertes` |
| `test_get_alertes_magasin_vide` | Vérifie qu'un magasin inexistant renvoie une liste vide plutôt qu'une erreur |

---

##  Structure du projet

```
stock-management-api/
│
├── main.py                # Points d'entrée FastAPI (routes et endpoints)
├── models.py               # Modèles SQLAlchemy (Product, Stock)
├── schemas_stock.py        # Schémas de validation Pydantic
├── crud.py                 # Couche métier (accès et règles de gestion des données)
├── database.py              # Configuration de la connexion Oracle et des sessions
├── seed.py                  # Script de peuplement des données de test (Faker)
├── test_main.py             # Suite de tests automatisés Pytest
├── .env                      # Variables d'environnement (non versionné)
├── .gitignore
└── README.md
```

---

##  Licence

Ce projet est distribué sous licence **MIT**. Vous êtes libre de l'utiliser, de le modifier et de le redistribuer dans le respect des termes de cette licence.

---

<div align="center">

**Développé dans le cadre d'un projet de fin d'études**

</div>
