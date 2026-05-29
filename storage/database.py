import sqlite3
import os

class Database:
    def __init__(self, db_name="data/simple_notes.db"):
        os.makedirs(os.path.dirname(db_name), exist_ok=True)
        self.conn = sqlite3.connect(db_name)
        self.create_tables()
        self.migrate_schema()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT,
                scroll_pos INTEGER DEFAULT 0,
                cursor_pos INTEGER DEFAULT 0,
                position INTEGER DEFAULT 0
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        self.conn.commit()

    def migrate_schema(self):
        cursor = self.conn.cursor()
        cursor.execute("PRAGMA table_info(pages)")
        columns = [info[1] for info in cursor.fetchall()]
        if 'position' not in columns:
            cursor.execute("ALTER TABLE pages ADD COLUMN position INTEGER DEFAULT 0")
            self.conn.commit()