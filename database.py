import sqlite3
import os

DB_PATH = 'tracker.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Создаем таблицы, если их еще нет
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS food_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food TEXT NOT NULL,
            grams INTEGER NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            calories REAL NOT NULL,
            protein REAL NOT NULL,
            fat REAL NOT NULL,
            carbs REAL NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS water_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount INTEGER NOT NULL
        )
    ''')
    
    # Добавляем базовые продукты (только если таблица пустая)
    cursor.execute('SELECT COUNT(*) FROM products')
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO products (name, calories, protein, fat, carbs) VALUES ('Курица', 165, 31, 3.6, 0)")
        cursor.execute("INSERT INTO products (name, calories, protein, fat, carbs) VALUES ('Рис', 130, 2.7, 0.3, 28)")
        cursor.execute("INSERT INTO products (name, calories, protein, fat, carbs) VALUES ('Яйцо', 155, 13, 11, 1.1)")
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("База данных готова!")