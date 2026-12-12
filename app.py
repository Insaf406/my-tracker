from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from database import init_db

app = Flask(__name__)
init_db()

def get_db_connection():
    conn = sqlite3.connect('tracker.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    conn = get_db_connection()
    foods = conn.execute('''
        SELECT food_log.id, food_log.food, food_log.grams, 
               products.calories, products.protein, products.fat, products.carbs
        FROM food_log
        LEFT JOIN products ON food_log.food = products.name COLLATE NOCASE
        ORDER BY food_log.id DESC
    ''').fetchall()
    
    # Считаем выпитую воду за всё время (или можно за сегодня)
    water_data = conn.execute('SELECT SUM(amount) as total_water FROM water_log').fetchone()
    total_water = water_data['total_water'] if water_data['total_water'] else 0
    
    conn.close()
    return render_template('index.html', foods=foods, total_water=total_water)

@app.route('/add', methods=['POST'])
def add_food():
    food_name = request.form.get('food')
    food_grams = request.form.get('grams')
    
    conn = get_db_connection()
    product = conn.execute('SELECT name FROM products WHERE name = ? COLLATE NOCASE', (food_name,)).fetchone()
    
    if product:
        correct_name = product['name']
        conn.execute('INSERT INTO food_log (food, grams) VALUES (?, ?)', (correct_name, food_grams))
    else:
        conn.execute('INSERT INTO food_log (food, grams) VALUES (?, ?)', (food_name, food_grams))
        
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

# НОВЫЙ МАРШРУТ: Добавление воды
@app.route('/add_water', methods=['POST'])
def add_water():
    conn = get_db_connection()
    # Добавляем 250 мл
    conn.execute('INSERT INTO water_log (amount) VALUES (250)')
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

# ... (твой предыдущий код сверху) ...

# НОВЫЙ МАРШРУТ: Добавление нового продукта в справочник
@app.route('/add_product', methods=['POST'])
def add_product():
    # Получаем данные из формы
    name = request.form.get('name')
    calories = request.form.get('calories')
    protein = request.form.get('protein')
    fat = request.form.get('fat')
    carbs = request.form.get('carbs')
    
    conn = get_db_connection()
    try:
        # Вставляем новый продукт в базу
        conn.execute('''
            INSERT INTO products (name, calories, protein, fat, carbs) 
            VALUES (?, ?, ?, ?, ?)
        ''', (name, calories, protein, fat, carbs))
        conn.commit()
    except sqlite3.IntegrityError:
        # Если такой продукт уже есть, ничего не делаем (или можно вывести ошибку)
        print(f"Продукт {name} уже существует в базе.")
    finally:
        conn.close()
        
    return redirect(url_for('home'))

# ... (твой код с app.run внизу) ...
if __name__ == '__main__':
    app.run(debug=True)