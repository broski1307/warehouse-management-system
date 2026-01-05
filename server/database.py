import sqlite3

class DatabaseManager:
    def __init__(self, db_file):
        self.db_file = db_file
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_file)

    def init_db(self):
        query_users = """CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE, password_hash TEXT, role TEXT, email TEXT, created_at TEXT)"""
        query_products = """CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, category TEXT, quantity INTEGER, price REAL, date_added TEXT)"""
        self.execute_query(query_users)
        self.execute_query(query_products)

        query_history = """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action_type TEXT,
            details TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )"""
        self.execute_query(query_history)

    def execute_query(self, query, params=()):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor

    def fetch_all(self, query, params=()):
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_user_by_username(self, username):
        res = self.fetch_all("SELECT * FROM users WHERE username = ?", (username,))
        return res[0] if res else None

    def add_user(self, user_obj):
        query = "INSERT INTO users (username, password_hash, role, email, created_at) VALUES (?, ?, ?, ?, ?)"
        self.execute_query(query, (user_obj.username, user_obj.password_hash, user_obj.role, user_obj.email, user_obj.created_at))