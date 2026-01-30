# NetraMark Biomedical API

API REST pour la gestion de données d'essais cliniques : patients, biomarqueurs et analyses de laboratoire.

Construit avec FastAPI, SQLAlchemy async, Pydantic v2, Alembic et pytest.

## Stack technique

- **FastAPI** — framework web async
- **SQLAlchemy 2.0** — ORM avec support asyncio (aiosqlite)
- **Pydantic v2** — validation et sérialisation
- **Alembic** — migrations de base de données
- **pytest** — tests unitaires et d'intégration
- **JWT** — authentification via python-jose + passlib

## Installation

```bash
# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate sur Windows

# Installer les dépendances
pip install -r requirements.txt

# Copier la config
cp .env.example .env
```

## Lancer l'API

```bash
uvicorn app.main:app --reload
```

L'API est accessible sur http://localhost:8000

Documentation Swagger : http://localhost:8000/docs

## Migrations (Alembic)

```bash
# Appliquer les migrations
alembic upgrade head

# Générer une nouvelle migration après modification des modèles
alembic revision --autogenerate -m "description"
```

Note : au démarrage, l'app crée automatiquement les tables si elles n'existent pas (mode dev). En prod, utiliser Alembic.

## Tests

```bash
# Lancer tous les tests
pytest -v

# Avec couverture
pytest -v --cov=app --cov-report=term-missing
```

Les tests utilisent une base SQLite en mémoire, donc aucune config externe n'est nécessaire.

## Structure du projet

```
app/
├── main.py              # Point d'entrée, lifespan, middleware
├── config.py            # Settings via pydantic-settings
├── core/
│   ├── database.py      # Engine async + session factory
│   ├── security.py      # JWT + bcrypt
│   ├── pagination.py    # PaginatedResponse générique
│   └── exceptions.py    # Exceptions HTTP custom
├── models/              # Modèles SQLAlchemy
├── schemas/             # Schémas Pydantic (validation I/O)
├── services/            # Logique métier
├── api/v1/              # Routes (auth, patients, biomarkers, analyses)
└── middleware/           # Logging des requêtes
```

## Endpoints principaux

| Méthode | Route | Description |
|---------|-------|-------------|
| POST | `/api/v1/auth/register` | Inscription |
| POST | `/api/v1/auth/login` | Connexion (retourne JWT) |
| GET | `/api/v1/patients` | Liste des patients (paginée, filtrable) |
| POST | `/api/v1/patients` | Créer un patient |
| GET | `/api/v1/biomarkers` | Liste des biomarqueurs |
| POST | `/api/v1/analyses` | Créer une analyse avec résultats imbriqués |
| GET | `/api/v1/analyses/stats/summary` | Stats agrégées par biomarqueur/groupe de traitement |

Tous les endpoints (sauf auth) nécessitent un token JWT dans le header `Authorization: Bearer <token>`.

## Docker

```bash
docker compose up --build
```

## Modèle de données

```
Patient 1──* Analysis 1──* AnalysisResult *──1 Biomarker
```

- **Patient** : identifiant externe, diagnostic, groupe de traitement, date d'inclusion
- **Biomarker** : code (CRP, BDNF...), unité, plage normale, catégorie
- **Analysis** : prélèvement à un timepoint donné (Baseline, Week-4...)
- **AnalysisResult** : valeur mesurée + flag anormal (calculé automatiquement)
