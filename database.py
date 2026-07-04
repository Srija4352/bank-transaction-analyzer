import sqlite3
import os
from typing import List, Tuple, Dict, Any

class BankDB:
    """Manages all database interactions for the Bank Transaction Analyzer CLI."""
    
    def __init__(self, db_name: str = "bank_analyzer.db", schema_file: str = "schema.sql"):
        self.db_name = db_name
        self._init_db(schema_file)

    def _get_connection(self) -> sqlite3.Connection:
        """Returns a standard sqlite3 connection with foreign keys enabled."""
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self, schema_file: str) -> None:
        """Initializes database tables using the schema file if they do not exist."""
        if not os.path.exists(schema_file):
            # Fallback inline schema if file is missing to keep code resilient
            schema_content = """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, date TEXT NOT NULL,
                type TEXT NOT NULL, amount REAL NOT NULL, category TEXT NOT NULL, description TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );
            """
        else:
            with open(schema_file, "r") as f:
                schema_content = f.read()

        try:
            with self._get_connection() as conn:
                conn.executescript(schema_content)
        except sqlite3.Error as e:
            print(f"[Database Error] Initialization failed: {e}")

    # --- User Management ---
    def create_user(self, username: str, password_hash: str) -> bool:
        """Registers a new user. Returns True if successful, False if username exists."""
        query = "INSERT INTO users (username, password_hash) VALUES (?, ?)"
        try:
            with self._get_connection() as conn:
                conn.execute(query, (username, password_hash))
                return True
        except sqlite3.IntegrityError:
            return False
        except sqlite3.Error as e:
            print(f"[Database Error] Sign up failed: {e}")
            return False

    def get_user(self, username: str) -> Tuple[Any, ...]:
        """Fetches a user profile by username."""
        query = "SELECT id, username, password_hash FROM users WHERE username = ?"
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(query, (username,))
                return cursor.fetchone()
        except sqlite3.Error as e:
            print(f"[Database Error] Querying user failed: {e}")
            return None

    # --- Transaction Management ---
    def log_transaction(self, user_id: int, date: str, t_type: str, amount: float, category: str, desc: str) -> bool:
        """Logs a financial transaction to the database."""
        query = """
            INSERT INTO transactions (user_id, date, type, amount, category, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        try:
            with self._get_connection() as conn:
                conn.execute(query, (user_id, date, t_type.lower(), amount, category.lower(), desc))
                return True
        except sqlite3.Error as e:
            print(f"[Database Error] Logging transaction failed: {e}")
            return False

    def get_transactions(self, user_id: int, category: str = None, t_type: str = None) -> List[Dict[str, Any]]:
        """Retrieves user transactions with optional column filtering."""
        query = "SELECT date, type, amount, category, description FROM transactions WHERE user_id = ?"
        params = [user_id]

        if category:
            query += " AND category = ?"
            params.append(category.lower())
        if t_type:
            query += " AND type = ?"
            params.append(t_type.lower())
            
        query += " ORDER BY date DESC"

        try:
            with self._get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"[Database Error] Fetching transactions failed: {e}")
            return []

    # --- Analytics & Reporting Aggregates ---
    def get_category_summary(self, user_id: int, t_type: str = "expense") -> List[Tuple[str, float]]:
        """Aggregates spending/income totals mapped across discrete operational categories."""
        query = """
            SELECT category, SUM(amount) as total
            FROM transactions
            WHERE user_id = ? AND type = ?
            GROUP BY category
            ORDER BY total DESC
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(query, (user_id, t_type.lower()))
                return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"[Database Error] Category analysis failed: {e}")
            return []

    def get_high_value_alerts(self, user_id: int, threshold: float = 1000.0) -> List[Dict[str, Any]]:
        """Flags transactions exceeding a specific monetary threshold limit."""
        query = """
            SELECT date, type, amount, category, description
            FROM transactions
            WHERE user_id = ? AND amount >= ?
            ORDER BY amount DESC
        """
        try:
            with self._get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(query, (user_id, threshold))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"[Database Error] High-value alert generation failed: {e}")
            return []