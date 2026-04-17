# Projet LangChain — Agent Financier

Agent LangChain avec 15 outils (base SQLite, cours boursiers réels via yfinance,
recherche web Tavily, calculs financiers, recommandation, portefeuille, REPL Python),
mémoire conversationnelle et interface Streamlit.

## Parties implémentées (16/20)

| Partie | Intitulé | Points |
|--------|---------------------------------------------|--------|
| A1 | Base de données SQLite (`sqlite3`)          | 2 pts  |
| A2 | Cours boursiers réels (yfinance)            | 2 pts  |
| A3 | Recherche web (TavilySearch)                | 2 pts  |
| B1 | Calcul de portefeuille boursier             | 2 pts  |
| B2 | PythonREPLTool (`langchain_experimental`)   | 4 pts  |
| C1 | Interface Streamlit                         | 2 pts  |
| C2 | Mémoire conversationnelle                   | 2 pts  |

> D1 (API REST FastAPI) volontairement non traité.

## Prérequis

- Python 3.10+
- Clés API :
  - `OPENAI_API_KEY` (OpenAI)
  - `TAVILY_API_KEY` (https://tavily.com — gratuit)

## Installation

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirement.txt
cp .env.example .env                # puis éditer .env avec vos clés
python init_db.py                   # crée database.db et insère les données
```

## Lancement

### CLI — scénario de démonstration de la mémoire

```bash
python main.py
```

Exécute 3 questions enchaînées (A1 + C2 + recommandation) :
1. « Donne-moi les infos du client Sophie Bernard »
2. « Quel produit lui recommandes-tu ? »
3. « Calcule le prix TTC et dis-moi si elle peut se le permettre »

### Interface Streamlit

```bash
streamlit run app.py
```

- Champ de saisie en bas de page
- Historique des échanges dans la page
- Sidebar listant les outils disponibles
- Bouton de réinitialisation de la conversation

## Outils disponibles pour l'agent

| Outil | Rôle |
|----------------------|--------------------------------------------------|
| `rechercher_client` | Lookup SQLite par ID ou nom (A1) |
| `rechercher_produit`| Lookup SQLite produit (A1) |
| `cours_action` | Cours boursier réel via yfinance (A2) |
| `cours_crypto` | Cours crypto simulé |
| `calculer_tva` | TVA + prix TTC |
| `calculer_interets` | Intérêts composés |
| `calculer_marge` | Marge commerciale |
| `calculer_mensualite`| Mensualité de prêt |
| `convertir_devise` | Conversion devises (Frankfurter) |
| `resumer_texte` | Résumé + statistiques |
| `formater_rapport` | Rendu `Cle:Val` → rapport |
| `extraire_mots_cles`| Extraction mots-clés |
| `recommander_produits`| Recommandations filtrées |
| `calculer_portefeuille`| Valorisation portefeuille (yfinance) (B1) |
| `PythonREPL` | Exécution Python ad-hoc (B2 — ⚠ sandbox absent) |
| `tavily_search_results_json` | Recherche web temps réel (A3) |

## Structure

```
.
├── agent.py              # tools + creer_agent() (mémoire)
├── main.py               # CLI + démo mémoire (C2)
├── app.py                # Interface Streamlit (C1)
├── init_db.py            # Crée database.db et insère les seed (A1)
├── database.db           # Généré par init_db.py — non versionné
├── requirement.txt
├── .env.example
└── tools/
    ├── database.py       # Requêtes SQL (A1)
    ├── finance.py        # yfinance (A2)
    ├── portefeuille.py   # Valorisation portefeuille (B1)
    ├── calcul.py         # TVA, intérêts, marge, prêt
    ├── api_publique.py   # Conversion devises
    ├── text.py           # Résumé / mots-clés / rapport
    └── recommandation.py # Catalogue filtré
```

## Sécurité

`PythonREPLTool` exécute du code Python arbitraire. Ne jamais exposer cette
application en production sans sandbox (Docker isolé, utilisateur sans droits,
etc.).
