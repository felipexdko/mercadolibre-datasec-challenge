# Python 3.11+
"""
Ejecuta applicant_query.sql contra una BD SQLite en memoria con datos de ejemplo.
Uso: python run_sql_local.py
"""

import sqlite3
from pathlib import Path

def main() -> None:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row

    # Esquema según el challenge (tipos aproximados para SQLite)
    conn.executescript("""
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            first_name TEXT,
            last_name TEXT
        );
        CREATE TABLE campaigns (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            name TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        );
        CREATE TABLE events (
            dt TEXT,
            campaign_id INTEGER,
            status TEXT,
            FOREIGN KEY (campaign_id) REFERENCES campaigns(id)
        );
    """)

    # Datos de ejemplo del PDF del challenge
    conn.executemany(
        "INSERT INTO customers (id, first_name, last_name) VALUES (?, ?, ?)",
        [(1, "Whitney", "Ferrero"), (2, "Dickie", "Romera")],
    )
    conn.executemany(
        "INSERT INTO campaigns (id, customer_id, name) VALUES (?, ?, ?)",
        [
            (1, 1, "Upton Group"),
            (2, 1, "Roob, Hudson and Rippin"),
            (3, 1, "McCullough, Rempel and Larson"),
            (4, 1, "Lang and Sons"),
            (5, 2, "Ruecker, Hand and Haley"),
        ],
    )
    events = [
        ("2021-12-02 13:52:00", 1, "failure"),
        ("2021-12-02 08:17:48", 2, "failure"),
        ("2021-12-02 08:18:17", 2, "failure"),
        ("2021-12-01 11:55:32", 3, "failure"),
        ("2021-12-01 06:53:16", 4, "failure"),
        ("2021-12-02 04:51:09", 4, "failure"),
        ("2021-12-01 06:34:04", 5, "failure"),
        ("2021-12-02 03:21:18", 5, "failure"),
        ("2021-12-01 03:18:24", 5, "failure"),
        ("2021-12-02 15:32:37", 1, "success"),
        ("2021-12-01 04:23:20", 1, "success"),
        ("2021-12-02 06:53:24", 1, "success"),
        ("2021-12-02 08:01:02", 2, "success"),
        ("2021-12-01 15:57:19", 2, "success"),
        ("2021-12-02 16:14:34", 3, "success"),
        ("2021-12-02 21:56:38", 3, "success"),
        ("2021-12-01 05:54:43", 4, "success"),
        ("2021-12-02 17:56:45", 4, "success"),
        ("2021-12-02 11:56:50", 4, "success"),
        ("2021-12-02 06:08:20", 5, "success"),
    ]
    conn.executemany(
        "INSERT INTO events (dt, campaign_id, status) VALUES (?, ?, ?)",
        events,
    )
    conn.commit()

    # Cargar y ejecutar la query del challenge
    query_path = Path(__file__).parent / "applicant_query.sql"
    query = query_path.read_text(encoding="utf-8")
    # Quitar comentarios para SQLite (opcional; SQLite ignora --)
    query = "\n".join(
        line for line in query.splitlines()
        if line.strip() and not line.strip().startswith("--")
    )

    cur = conn.execute(query)
    rows = cur.fetchall()
    print("customer\tfailures")
    print("-" * 30)
    for row in rows:
        print(f"{row['customer']}\t{row['failures']}")

    conn.close()
    print("\n(BD en memoria cerrada.)")


if __name__ == "__main__":
    main()
