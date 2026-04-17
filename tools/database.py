import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "database.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def rechercher_client(query: str) -> str:
    """Recherche un client par ID (ex: C001) ou par nom (LIKE)."""
    query = query.strip()
    if not query:
        return "Requête vide."

    try:
        with _connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM clients WHERE id = ?", (query.upper(),))
            row = cur.fetchone()
            if row is None:
                cur.execute(
                    "SELECT * FROM clients WHERE LOWER(nom) LIKE ? LIMIT 1",
                    (f"%{query.lower()}%",),
                )
                row = cur.fetchone()
    except sqlite3.Error as exc:
        return f"Erreur base de données : {exc}"

    if row is None:
        return f"Aucun client trouvé pour : '{query}'"

    return (
        f"Client : {row['nom']} | Solde : {row['solde_compte']:.2f} € "
        f"| Type de compte : {row['type_compte']}"
    )


def rechercher_produit(query: str) -> str:
    """Recherche un produit par ID ou nom. Retourne prix HT, TVA, TTC, stock."""
    query = query.strip()
    if not query:
        return "Requête vide."

    try:
        with _connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM produits WHERE id = ?", (query.upper(),))
            row = cur.fetchone()
            if row is None:
                cur.execute(
                    "SELECT * FROM produits WHERE LOWER(nom) LIKE ? LIMIT 1",
                    (f"%{query.lower()}%",),
                )
                row = cur.fetchone()
    except sqlite3.Error as exc:
        return f"Erreur base de données : {exc}"

    if row is None:
        return f"Aucun produit trouvé pour : '{query}'"

    tva = row["prix_ht"] * 0.20
    prix_ttc = row["prix_ht"] + tva
    return (
        f"Produit : {row['nom']} | Prix HT : {row['prix_ht']:.2f} € "
        f"| TVA : {tva:.2f} € | Prix TTC : {prix_ttc:.2f} € | Stock : {row['stock']}"
    )


def lister_tous_les_clients(query: str = "") -> str:
    """Retourne la liste complète de tous les clients."""
    try:
        with _connect() as conn:
            rows = conn.execute(
                "SELECT id, nom, type_compte, solde_compte FROM clients ORDER BY id"
            ).fetchall()
    except sqlite3.Error as exc:
        return f"Erreur base de données : {exc}"

    result = "Liste des clients :\n"
    for row in rows:
        result += (
            f"  {row['id']} : {row['nom']} | {row['type_compte']} "
            f"| Solde : {row['solde_compte']:.2f} €\n"
        )
    return result


if __name__ == "__main__":
    print("=== Test rechercher_client ===")
    print(rechercher_client("Marie Dupont"))
    print(rechercher_client("C002"))
    print(rechercher_client("inconnu"))

    print("\n=== Test rechercher_produit ===")
    print(rechercher_produit("P001"))
    print(rechercher_produit("Souris"))
    print(rechercher_produit("inconnu"))

    print("\n=== Test lister_tous_les_clients ===")
    print(lister_tous_les_clients())
