# Stock Management API (FastAPI & Oracle Database)

API backend professionnelle construite avec **FastAPI**, **SQLAlchemy** et connectée à une base de données **Oracle XE 21c**. Ce projet implémente un système complet de gestion d'inventaire de vente au détail (Retail) intégrant un moteur d'alertes en temps réel pour les ruptures de stock.

---

## 🚀 Fonctionnalités Clés
*   **Gestion CRUD complète** des produits et de l'allocation des stocks.
*   **Moteur d'alertes en temps réel** (`GET /alertes`) filtrable par magasin.
*   **Robustesse applicative** : Contrôle strict et blocage automatique des entrées invalides (quantités négatives) dans la couche CRUD avec renvoi de codes d'erreur HTTP adéquats (400 Bad Request).
*   **Exportation de données** : Génération et téléchargement dynamique de rapports d'inventaire au format Excel (.xlsx) avec ajustement automatique des colonnes.
*   **Tests automatisés** : Couverture complète de tests unitaires et comportementaux avec `pytest`.

---

## 🛠️ Installation et Configuration

Suivez ces étapes pour installer et lancer le projet localement.

### 1. Cloner le projet et préparer l'environnement
```bash
# Accéder au dossier du projet
cd stock-api

# Créer un environnement virtuel Python
python -m venv venv

# Activer l'environnement virtuel (Windows)
.\venv\Scripts\activate