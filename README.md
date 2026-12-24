# OuScrap

Plateforme de veille et de collecte de documents (appels d'offres, offres d'emploi IT/sécurité) :
backend **FastAPI** + **Celery/Redis** + **PostgreSQL/SQLite**, frontend **React (Vite)**.

## Architecture

| Composant | Techno | Rôle |
|---|---|---|
| `backend/` | FastAPI, SQLAlchemy, Alembic | API REST `/api/v1`, WebSocket `/ws`, scrapers, authentification JWT |
| `backend/app/tasks/` | Celery + Beat | Collectes planifiées par utilisateur et cycle de vie des offres |
| `frontend/` | React 18, React Router 7, TanStack Query, Zustand, Vite 8 | Interface de veille (glassmorphisme, Archivo Black, Material Symbols) |
| `docker-compose.yml` | Postgres 16, Redis 7, backend, worker, beat, frontend Nginx | Déploiement complet |

## Fonctionnalités

### Collecte et documents

- Collecte multi-sources : `free-work`, `marches-publics`, `bceao`, `wuripay` et `j360` (désactivée par défaut à cause de l'anti-bot).
- Dates de publication et dates limites extraites et normalisées, région déduite des URLs et stockée sur chaque document.
- Validité calculée automatiquement : `valid` (valide), `expiring` (échéance sous 7 jours), `expired` (date dépassée), `unknown` (sans date limite).
- Classement automatique des documents du plus pertinent au moins pertinent selon les mots-clés, puis validité et région.
- Recherche plein texte, filtres Favoris et Archivage, vues tableau ou cartes, pagination, export CSV/JSON.
- Favoris, archives et notes par document.
- Les offres expirées sont archivées automatiquement et retirées de la liste principale Documents. Elles restent consultables dans Archives, puis sont supprimées définitivement 3 heures après leur archivage. Les offres non expirées archivées manuellement ne sont jamais purgées par ce mécanisme.

### Utilisateurs et veille

- Données isolées par utilisateur ; sources globales en lecture, modifications réservées aux administrateurs (`users.is_admin`).
- Mots-clés par défaut créés à l'inscription (`cybersécurité`, `sécurité`, `audit`, `pentest`, `réseau`, `RGPD`), supprimables sans être recréés au redémarrage.
- Classification par catégories et notation de pertinence par mots-clés (obligatoire, exclu, actif), gérées via des modales accessibles depuis Documents et Collectes.
- Collecte automatique toutes les 2 heures par défaut (120 minutes), activable et modifiable dans **Réglages > Planification des collectes**.
- WebSocket temps réel cloisonné par utilisateur.
- Authentification JWT, changement de mot de passe, réinitialisation par e-mail (SMTP optionnel : le lien est journalisé sans SMTP).
- Rate limiting des endpoints sensibles d'authentification via Redis (repli mémoire automatique si Redis est indisponible).

### Interface

- Tableau de bord compact : 4 indicateurs clés (Documents, Offres actives, Expirent bientôt, Collectes), répartitions Validité / Catégories / Régions, et section Derniers documents en bas.
- Thème glassmorphisme, titres en **Archivo Black** et icônes **Material Symbols Rounded** via Google Fonts.

## Arborescence

```text
.
├── backend/
│   ├── app/
│   │   ├── api/v1/          # routes REST (auth, documents, dashboard, archives, ...)
│   │   ├── models/          # modèles SQLAlchemy
│   │   ├── schemas/         # schémas Pydantic
│   │   ├── scrapers/        # sources et manager de collecte
│   │   ├── services/        # logique métier (documents, pertinence, cycle de vie, ...)
│   │   ├── tasks/           # Celery, Beat et planificateur
│   │   ├── utils/           # validité, région, nettoyage de texte
│   │   └── main.py          # application FastAPI et lifespan
│   ├── alembic/             # migrations
│   ├── Dockerfile
│   └── requirements.lock
├── frontend/
│   ├── src/
│   │   ├── components/      # layout, documents, dashboard, modales, communs
│   │   ├── hooks/           # requêtes TanStack Query, WebSocket
│   │   ├── pages/           # Dashboard, Documents, Collectes, Favoris, Archives, ...
│   │   ├── services/        # couche HTTP et WebSocket
│   │   └── styles/          # variables, layout, composants, animations
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
├── Makefile
└── .env.example
```

## Développement local

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.lock   # ou requirements.txt
cp ../.env.example .env            # renseigner SECRET_KEY (openssl rand -hex 32)
uvicorn app.main:app --reload --port 8000
```

- API : http://127.0.0.1:8000/api/v1
- Docs : http://127.0.0.1:8000/docs
- Santé : http://127.0.0.1:8000/health

Au démarrage, `ensure_schema()` crée les tables manquantes et applique les migrations SQLite idempotentes
(`user_id`, `is_admin`, suppression des profils, nettoyage des textes, désactivation de j360, dates limite,
région, `archived_at`, index unique des mots-clés par utilisateur). Avec PostgreSQL, `alembic upgrade head`
peut être exécuté sur une base vierge.

Le lifespan initialise aussi les sources par défaut, les mots-clés par défaut des comptes existants et
le nettoyage des offres expirées.

### Redis / Celery (optionnel en local)

```bash
redis-server --daemonize yes
cd backend
.venv/bin/celery -A app.tasks.celery_app.celery_app worker --loglevel=info
.venv/bin/celery -A app.tasks.celery_app.celery_app beat --loglevel=info
```

Sans Celery, la collecte manuelle et l'application fonctionnent normalement. Les collectes planifiées
nécessitent Celery Beat et Redis. L'archivage et la purge des offres expirées restent aussi appliqués
au démarrage et à chaque consultation des documents ou du tableau de bord.

### Frontend

```bash
cd frontend
npm ci
npm run dev   # http://localhost:5173 (proxy /api et /ws vers 127.0.0.1:8000)
```

## Docker Compose

Le fichier `docker-compose.yml` décrit la pile complète : PostgreSQL 16, Redis 7, backend FastAPI,
worker Celery, beat Celery et frontend Nginx, avec healthchecks, volumes persistants et réseau dédié.

```bash
cp .env.example .env   # renseigner SECRET_KEY, POSTGRES_PASSWORD et les ports si besoin
docker compose up --build -d
docker compose ps      # vérifier que tous les services sont healthy
docker compose logs -f backend worker beat
```

- Frontend : http://localhost:5173
- API : http://localhost:8000
- Santé API : http://localhost:8000/health
- Santé frontend : http://localhost:5173/healthz
- Arrêt : `docker compose down` (ajouter `-v` pour supprimer les volumes de données).

Le backend applique automatiquement le schéma au démarrage (`ensure_schema`). Les commandes `make up`,
`make down`, `make build`, `make logs`, `make ps`, `make restart` et `make test` sont disponibles.

Le worker et beat Celery exécutent la collecte automatique (toutes les 2 heures par défaut, réglable
dans Réglages), l'archivage des offres expirées et leur purge 3 heures après archivage.

### Fichiers Docker

- `docker-compose.yml` : services `db`, `redis`, `backend`, `worker`, `beat`, `frontend`, volumes et réseau.
- `backend/Dockerfile` + `backend/.dockerignore` : image Python 3.12, utilisateur non root, healthcheck.
- `frontend/Dockerfile` + `frontend/.dockerignore` : build Vite puis Nginx, healthcheck, proxy `/api/` et `/ws`.
- `frontend/nginx.conf` : fallback SPA, proxy API/WebSocket, cache des assets et en-têtes de sécurité.
- `.env.example` : toutes les variables (application, SMTP, PostgreSQL, ports).
- `Makefile` : raccourcis de lancement, logs et tests.

## Principaux endpoints

| Méthode | Route | Description |
|---|---|---|
| `POST` | `/api/v1/auth/register`, `/auth/login` | Inscription, connexion JWT |
| `POST` | `/api/v1/auth/forgot-password`, `/auth/reset-password` | Réinitialisation du mot de passe |
| `GET` | `/api/v1/dashboard/` | Statistiques, répartitions et derniers documents |
| `GET` | `/api/v1/documents/search` | Recherche et classement automatique (pertinence, validité, région) |
| `GET` | `/api/v1/documents/{id}` | Détail d'un document et gestion des notes |
| `GET` | `/api/v1/archives/` | Offres archivées (dont offres expirées) |
| `GET` | `/api/v1/favorites/` | Documents favoris |
| `GET` | `/api/v1/collections/` | Collectes et résultats |
| `GET` | `/api/v1/keywords/`, `/categories/` | Mots-clés et catégories de l'utilisateur |
| `GET` | `/api/v1/settings/` | Réglages utilisateur (planification, etc.) |
| `GET` | `/api/v1/exports/csv`, `/exports/json` | Export des documents |
| `WS` | `/ws?token=...` | Notifications temps réel par utilisateur |

## Tests et qualité

```bash
# Backend
cd backend && .venv/bin/python -m pytest -q

# Frontend
cd frontend && npm run lint && npm test && npm run build
```

Les vérifications se font en local via les commandes ci-dessus ou `make test` (tests backend, lint,
tests et build frontend). La validation Docker se fait avec `docker compose config -q` et
`docker compose build`.

## Sécurité

- Toutes les routes métier exigent un jeton Bearer valide (compte existant et actif vérifié en base).
- Données (documents, catégories, mots-clés, collections, réglages, notes, exports) isolées par utilisateur.
- Mutations de sources réservées aux administrateurs ; premier compte créé promu administrateur à la migration.
- Mots de passe hachés (bcrypt), jetons de réinitialisation courts (30 min) à usage unique par type.
- Échappement HTML à l'encodage (`&`, `<`, `>`) et restitution côté frontend sans injection.
- `SECRET_KEY` d'au moins 32 caractères obligatoire, CORS configurable, limitation de débit sur l'authentification.
- Conteneurs backend exécutés avec un utilisateur non root, en-têtes de sécurité Nginx, healthchecks Docker.

## Variables d'environnement

Voir `.env.example` : `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `DEBUG`, `ALLOWED_ORIGINS`,
`FRONTEND_URL`, `MAX_CONTENT_LENGTH`, `RESET_TOKEN_EXPIRE_MINUTES`, `SMTP_*` (envoi des e-mails de
réinitialisation), `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `BACKEND_PORT`, `FRONTEND_PORT`,
ainsi que `DATABASE_URL` et `REDIS_URL` pour le développement local.
