import sqlite3

class Database:
    def __init__(self):
        self.db_name = 'gost.db'
        self.create_tables()
        
    def create_tables(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gosts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL,
                name TEXT NOT NULL,
                url TEXT
                )
            ''')
        conn.commit()
        conn.close()
    
    def get_all_gosts(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM gosts ORDER BY code")
        gost = cursor.fetchall()
        conn.close()
        
        list = []
        for i in gost:
            list.append({
                'id': i[0],
                'code': i[1],
                'name': i[2],
                'url': i[3]
            })
        return list
    
    def add_gost(self, code, name, url):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO gosts (code, name, url) VALUES (?, ?, ?)", (code, name, url))
        conn.commit()
        gost_id = cursor.lastrowid
        conn.close()
        return gost_id
    
    def delete_gost(self, gost_id):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM gosts WHERE id = ?", (gost_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted