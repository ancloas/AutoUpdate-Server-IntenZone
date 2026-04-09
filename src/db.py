from sqlite3 import Connection, connect


def get_db_connection() -> Connection:
    """Establishes a connection to the SQLite database."""
    return connect("database.db")


def initialize_db():
    """Initializes the database with the necessary tables."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            version TEXT NOT NULL,
            download_url TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def add_update_in_db(version: str, download_url: str):
    """Adds a new update to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO updates (version, download_url)
        VALUES (?, ?)
    """, (version, download_url))
    conn.commit()
    conn.close()


def get_latest_update():
    """Retrieves the latest update from the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT version, download_url
        FROM updates
        ORDER BY created_at DESC
        LIMIT 1
    """)
    result = cursor.fetchone()
    conn.close()
    return result