class NotebookRepository:
    def __init__(self, db):
        self.db = db
        self.conn = db.conn

    def create_page(self, title):
        c = self.conn.cursor()
        c.execute("SELECT MAX(position) FROM pages")
        max_pos = c.fetchone()[0] or 0
        c.execute("INSERT INTO pages (title, content, position) VALUES (?, ?, ?)", 
                  (title, "", max_pos + 1))
        self.conn.commit()
        return c.lastrowid

    def get_all_pages(self):
        c = self.conn.cursor()
        c.execute("SELECT id, title FROM pages ORDER BY position ASC")
        return c.fetchall()

    def get_page(self, page_id):
        c = self.conn.cursor()
        c.execute("SELECT id, title, content, scroll_pos, cursor_pos FROM pages WHERE id = ?", (page_id,))
        return c.fetchone()

    def update_page(self, pid, title, content, scroll, cursor_idx):
        c = self.conn.cursor()
        c.execute("UPDATE pages SET title=?, content=?, scroll_pos=?, cursor_pos=? WHERE id=?",
                  (title, content, scroll, cursor_idx, pid))
        self.conn.commit()

    def update_title(self, pid, title):
        c = self.conn.cursor()
        c.execute("UPDATE pages SET title=? WHERE id=?", (title, pid))
        self.conn.commit()

    def delete_page(self, pid):
        c = self.conn.cursor()
        c.execute("DELETE FROM pages WHERE id=?", (pid,))
        self.conn.commit()

    def update_position(self, pid, pos):
        c = self.conn.cursor()
        c.execute("UPDATE pages SET position=? WHERE id=?", (pos, pid))
        self.conn.commit()

    def set_last_page(self, pid):
        c = self.conn.cursor()
        c.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('last_page', ?)", (str(pid),))
        self.conn.commit()

    def get_last_page(self):
        c = self.conn.cursor()
        c.execute("SELECT value FROM settings WHERE key='last_page'")
        res = c.fetchone()
        return int(res[0]) if res else None