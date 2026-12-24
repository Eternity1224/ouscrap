# OuScrap — Frontend

Interface React (Vite) de la plateforme de veille et de collecte **OuScrap**.
Le backend FastAPI se trouve dans `../backend` (API sous `/api/v1`, WebSocket sous `/ws`).

## Stack

- React 18 + React Router 7
- TanStack Query (état serveur, cache, mutations)
- Zustand (état UI : toasts, barre latérale)
- CSS pur : tokens (`variables.css`), BEM, responsive, `prefers-reduced-motion`
- Vite 8, ESLint 9, Vitest 5 + Testing Library

## Démarrage

```bash
npm install
cp .env.example .env   # facultatif : par défaut le proxy Vite pointe vers 127.0.0.1:8000
npm run dev            # http://localhost:5173
```

Prérequis : le backend doit tourner sur `http://127.0.0.1:8000`.

```bash
cd ../backend
.venv/bin/uvicorn app.main:app --reload --port 8000
```

## Scripts

| Commande | Rôle |
|---|---|
| `npm run dev` | Serveur de développement Vite (proxy `/api` et `/ws` vers FastAPI) |
| `npm run build` | Build de production dans `dist/` |
| `npm run preview` | Prévisualisation du build |
| `npm run lint` | Analyse ESLint |
| `npm test` | Tests Vitest (environnement jsdom) |

## Variables d'environnement

| Variable | Défaut | Description |
|---|---|---|
| `VITE_API_URL` | `/api/v1` | URL de base de l'API (le proxy Vite est utilisé si vide) |
| `VITE_WS_URL` | `ws(s)://<hôte>/ws` | URL du WebSocket (dérivée de `window.location` si vide) |

## Arborescence

```
frontend/
├── index.html
├── vite.config.js          # React, proxy /api et /ws, config Vitest
├── eslint.config.js
├── Dockerfile / nginx.conf # build + service statique avec proxy API/WS
├── src/
│   ├── main.jsx            # bootstrap + import des feuilles de style (ordre important)
│   ├── App.jsx             # QueryClientProvider + BrowserRouter + AuthProvider
│   ├── routes/AppRoutes.jsx
│   ├── layouts/MainLayout.jsx
│   ├── pages/              # Login, Register, Dashboard, Documents, DocumentDetails,
│   │                       # Collections, SearchProfiles, Favorites, Archives, Sources, NotFound
│   ├── components/
│   │   ├── auth/           # ProtectedRoute
│   │   ├── common/         # Button, Input, Select, Badge, Loading, EmptyState, Modal, Toast, Dropdown, Tooltip
│   │   ├── layout/         # Sidebar, Topbar, Breadcrumbs, PageHeader
│   │   ├── documents/      # Table, Card, Filtres, Recherche, Actions, Preview, FormModal
│   │   ├── collections/    # Card, Controls, Progress, History
│   │   ├── dashboard/      # StatCard, CategoryChart, CollectionChart, RecentDocuments
│   │   └── modals/         # Category, Keyword, Export, Note, SearchProfile, Schedule, Settings
│   ├── hooks/              # useAuth, useDocuments, useCollections, useCategories, useKeywords,
│   │                       # useSearchProfiles, useSettings, useSources, useWebSocket, useDebounce
│   ├── services/           # api.js (fetch + Bearer + 401), un module par ressource
│   ├── store/uiStore.js    # toasts + barre latérale mobile
│   ├── utils/              # constantes, debounce, formats date/nombre
│   ├── styles/             # variables, global, layout, components, animations, responsive
│   └── test/               # setup Vitest + tests
```

## Routes

| Route | Page | Accès |
|---|---|---|
| `/login`, `/register` | Connexion / inscription | Public |
| `/dashboard` | Statistiques, graphiques, documents récents | Connecté |
| `/documents` | Recherche, filtres, pagination, création, exports, catégories, mots-clés | Connecté |
| `/documents/:id` | Détail, favori, archive, lu/non lu, notes, suppression | Connecté |
| `/collections` | Lancement d'une collecte, historique, résultats détaillés | Connecté |
| `/profiles` | CRUD et planification des profils de recherche | Connecté |
| `/favorites`, `/archives` | Documents favoris / archivés | Connecté |
| `/sources` | CRUD des sources de scraping | Connecté |

## Comportements clés

- **Authentification** : jeton JWT stocké dans `localStorage` (`ouscrap_token`). Une réponse `401` efface le jeton et déclenche l'événement `auth:logout` ; `ProtectedRoute` redirige vers `/login`.
- **WebSocket** : `useWebSocket` ouvre `/ws?token=...` avec reconnexion exponentielle (max 30 s) et ping/pong ; chaque message non-`pong` est affiché en toast.
- **Sécurité d'affichage** : le contenu backend étant déjà échappé, il est rendu en texte brut (jamais de `dangerouslySetInnerHTML`).
- **États** : chaque page gère chargement, erreur, vide et succès ; les mutations affichent un toast.
- **Accessibilité** : HTML sémantique (`main`, `nav`, `header`, `article`), labels associés, `aria-*` sur modales/toasts, fermeture des modales par Échap, lien d'évitement possible vers `#contenu`.
- **Responsive** : barre latérale en tiroir sous 960 px, tableaux transformés en cartes sous 640 px.

## Docker

Le `Dockerfile` construit l'application puis la sert via Nginx, qui proxifie `/api/` et `/ws` vers `http://backend:8000`. Le réseau Docker doit donc exposer un service nommé `backend`.

```bash
docker build -t ouscrap-frontend .
docker run --rm -p 8080:80 ouscrap-frontend
```

## Notes

- Les onglets « Catégories », « Mots-clés », « Export », « Notes » et les réglages sont accessibles via des modales ; `SettingsModal` est disponible mais pas encore relié à un bouton de la barre supérieure.
- Le backend expose la mise à jour d'une source en `POST /sources/{id}` (et non `PUT`) ; `services/sources.js` en tient compte.
