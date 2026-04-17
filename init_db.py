import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "database.db"

CLIENTS_SEED = [
    ("C001", "Marie Dupont",    "marie.dupont@email.fr", "Paris",     15420.50, "Premium",  "2021-03-15", 8750.00),
    ("C002", "Jean Martin",     None,                    None,         3200.00, "Standard", None,         0.0),
    ("C003", "Sophie Bernard",  None,                    None,        28900.00, "VIP",      None,         0.0),
    ("C004", "Lucas Petit",     None,                    None,          750.00, "Standard", None,         0.0),
]

PRODUITS_SEED = [
    ("P001", "Ordinateur portable Pro", 899.00, 45),
    ("P002", "Souris ergonomique",       49.90, 120),
    ("P003", "Bureau réglable",         350.00, 18),
    ("P004", "Casque audio sans fil",   129.00, 67),
    ("P005", "Écran 27 pouces 4K",      549.00, 30),
]


def init_db(db_path: Path = DB_PATH) -> None:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.executescript(
        """
        DROP TABLE IF EXISTS clients;
        DROP TABLE IF EXISTS produits;

        CREATE TABLE clients (
            id               TEXT PRIMARY KEY,
            nom              TEXT NOT NULL,
            email            TEXT,
            ville            TEXT,
            solde_compte     REAL NOT NULL,
            type_compte      TEXT NOT NULL,
            date_inscription TEXT,
            achats_total     REAL DEFAULT 0
        );

        CREATE TABLE produits (
            id       TEXT PRIMARY KEY,
            nom      TEXT NOT NULL,
            prix_ht  REAL NOT NULL,
            stock    INTEGER NOT NULL
        );
        """
    )

    cur.executemany(
        "INSERT INTO clients VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        CLIENTS_SEED,
    )
    cur.executemany(
        "INSERT INTO produits VALUES (?, ?, ?, ?)",
        PRODUITS_SEED,
    )

    conn.commit()
    conn.close()
    print(f"Base initialisée : {db_path}")
    print(f"  clients  : {len(CLIENTS_SEED)} lignes")
    print(f"  produits : {len(PRODUITS_SEED)} lignes")


if __name__ == "__main__":
    init_db()
