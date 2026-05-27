from .database import Database

class NotebookRepository:
    def __init__(self):
        self.db = Database()
        self.conn = self.db.get_connection()

    def create_page(self, title="Nova Página"):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO pages (title, content) VALUES (?, ?)", (title, ""))
        self.conn.commit()
        return cursor.lastrowid

    def get_all_pages(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, title FROM pages ORDER BY updated_at DESC")
        return cursor.fetchall()

    def get_page(self, page_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, title, content, scroll_pos, cursor_pos FROM pages WHERE id = ?", (page_id,))
        return cursor.fetchone()

    def update_page(self, page_id, title, content, scroll, cursor_pos):
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE pages 
            SET title = ?, content = ?, scroll_pos = ?, cursor_pos = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = ?
        """, (title, content, scroll, cursor_pos, page_id))
        self.conn.commit()

    def delete_page(self, page_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM pages WHERE id = ?", (page_id,))
        self.conn.commit()

    def set_last_page(self, page_id):
        cursor = self.conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('last_page', ?)", (str(page_id),))
        self.conn.commit()

    def get_last_page(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key = 'last_page'")
        result = cursor.fetchone()
        return int(result[0]) if result else None