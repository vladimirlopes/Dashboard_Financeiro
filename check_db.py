import sqlite3

conn = sqlite3.connect('financeiro.db')
cursor = conn.cursor()
cursor.execute('SELECT sql FROM sqlite_master WHERE type="table"')
schemas = cursor.fetchall()
for schema in schemas:
    print(schema[0])
conn.close()
