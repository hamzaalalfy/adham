import os
import sqlite3
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import json

app = Flask(__name__, static_folder='static', static_url_path='/')
app.secret_key = 'super_secret_key_change_me_in_production'

DB_FILE = 'database.db'

# Admin credentials (default)
ADMIN_USERNAME = 'Adham Azmy'
ADMIN_PASSWORD_HASH = generate_password_hash('792006..')

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price INTEGER NOT NULL,
                old_price INTEGER,
                image TEXT NOT NULL,
                badges TEXT,
                sizes TEXT,
                rating REAL,
                description TEXT,
                notes_top TEXT,
                notes_heart TEXT,
                notes_base TEXT
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                governorate TEXT NOT NULL,
                address TEXT NOT NULL,
                payment_method TEXT NOT NULL,
                total INTEGER NOT NULL,
                items TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        ''')
        
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM products')
        if cursor.fetchone()[0] == 0:
            seed_data = [
                ("رويال عود (Royal Oud)", "عطور رجالية", 2500, 3000, "assets/images/product_1.jpg", "best-seller,discount", "50ml,100ml", 5.0, "عطر رويال عود يجسد الفخامة والقوة.", "الليمون، الفلفل الوردي، البرغموت", "خشب الأرز، الغلابانوم، حشيشة الملاك", "العود، خشب الصندل، المسك"),
                ("جولدن أورا (Golden Aura)", "عطور نسائية", 1800, None, "assets/images/product_2.jpg", "new", "30ml,50ml,100ml", 4.5, "عطر مفعم بالأنوثة والجاذبية.", "الياسمين، زهر البرتقال", "الورد، مسك الروم", "الفانيليا، المسك الأبيض، خشب الصندل"),
                ("مسك الشرق (Oriental Musk)", "عطور للجنسين", 3200, None, "assets/images/product_3.jpg", "premium", "50ml,100ml", 5.0, "عطر شرقي بامتياز.", "الزعفران، جوزة الطيب", "الورد الطائفي، الباتشولي", "المسك، العنبر، خشب العود")
            ]
            conn.executemany('''
                INSERT INTO products (name, category, price, old_price, image, badges, sizes, rating, description, notes_top, notes_heart, notes_base)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', seed_data)
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('whatsapp', '201022550532')")

init_db()

# --- Frontend Routes ---
@app.route('/')
@app.route('/index.html')
def index():
    return render_template('index.html')

@app.route('/<path:page>.html')
def pages(page):
    try:
        return render_template(f'{page}.html')
    except:
        return "Page not found", 404

# --- API Routes ---
@app.route('/api/products', methods=['GET'])
def get_products():
    with get_db() as conn:
        products = conn.execute('SELECT * FROM products').fetchall()
        result = []
        for p in products:
            # Parse dynamic sizes
            sizes_raw = p['sizes']
            sizes_list = []
            if sizes_raw:
                try:
                    if sizes_raw.strip().startswith('['):
                        sizes_list = json.loads(sizes_raw)
                    else:
                        old_sizes = sizes_raw.split(',')
                        sizes_list = [{"size": s.strip(), "price": p['price']} for s in old_sizes]
                except:
                    sizes_list = [{"size": "50ml", "price": p['price']}]
            
            result.append({
                'id': p['id'],
                'name': p['name'],
                'category': p['category'],
                'price': p['price'], # base price
                'oldPrice': p['old_price'],
                'image': p['image'],
                'badges': p['badges'].split(',') if p['badges'] else [],
                'sizes': sizes_list,
                'rating': p['rating'],
                'description': p['description'],
                'notes': {
                    'top': p['notes_top'],
                    'heart': p['notes_heart'],
                    'base': p['notes_base']
                }
            })
        return jsonify(result)

@app.route('/api/checkout', methods=['POST'])
def checkout():
    data = request.json
    with get_db() as conn:
        conn.execute('''
            INSERT INTO orders (customer_name, customer_phone, governorate, address, payment_method, total, items)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            f"{data.get('firstName')} {data.get('lastName')}",
            data.get('phone'),
            data.get('governorate'),
            data.get('address'),
            data.get('paymentMethod'),
            data.get('total'),
            json.dumps(data.get('items'))
        ))
        conn.commit()
    return jsonify({"success": True, "message": "Order placed successfully"})

@app.route('/api/settings', methods=['GET'])
def get_settings():
    with get_db() as conn:
        settings = conn.execute('SELECT * FROM settings').fetchall()
        return jsonify({s['key']: s['value'] for s in settings})

# --- Admin Routes ---
@app.route('/admin')
def admin_root():
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/dashboard')
def admin_dashboard():
    conn = get_db()
    products_raw = conn.execute("SELECT * FROM products").fetchall()
    
    products = []
    for p in products_raw:
        p_dict = dict(p)
        sizes_raw = p_dict['sizes']
        sizes_list = []
        if sizes_raw:
            try:
                if sizes_raw.strip().startswith('['):
                    sizes_list = json.loads(sizes_raw)
                else:
                    sizes_list = [{"size": s.strip(), "price": p_dict['price']} for s in sizes_raw.split(',')]
            except:
                sizes_list = [{"size": "50ml", "price": p_dict['price']}]
        p_dict['parsed_sizes'] = sizes_list
        products.append(p_dict)
        
    orders = conn.execute("SELECT * FROM orders ORDER BY created_at DESC").fetchall()
    
    settings = {}
    rows = conn.execute("SELECT key, value FROM settings").fetchall()
    for row in rows:
        settings[row['key']] = row['value']
        
    conn.close()
    return render_template('admin/dashboard.html', products=products, orders=orders, settings=settings)

# --- Admin APIs ---
@app.route('/api/admin/products', methods=['POST'])
def add_product():
    data = request.form
    image_file = request.files.get('image')
    image_path = 'assets/images/default.jpg'
    
    if image_file:
        filename = image_file.filename
        filepath = os.path.join(app.static_folder, 'assets', 'images', filename)
        image_file.save(filepath)
        image_path = f"assets/images/{filename}"

    # Handle dynamic sizes and prices
    sizes_input = request.form.getlist('sizes[]')
    prices_input = request.form.getlist('prices[]')
    sizes_data = []
    min_price = 0
    
    if sizes_input and prices_input:
        for i in range(len(sizes_input)):
            size_name = sizes_input[i].strip()
            if not size_name:
                continue
            try:
                size_price = int(prices_input[i])
            except:
                size_price = 0
            sizes_data.append({"size": size_name, "price": size_price})
            if min_price == 0 or size_price < min_price:
                min_price = size_price

    if not sizes_data:
        try:
            min_price = int(data.get('price', 0))
        except:
            min_price = 0
        sizes_data = [{"size": "50ml", "price": min_price}, {"size": "100ml", "price": min_price}]
        
    sizes_json = json.dumps(sizes_data)

    with get_db() as conn:
        conn.execute('''
            INSERT INTO products (name, category, price, old_price, image, badges, sizes, rating, description, notes_top, notes_heart, notes_base)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('name'), data.get('category'), min_price,
            data.get('old_price') or None, image_path, data.get('badges', ''),
            sizes_json, 5.0, data.get('description'),
            data.get('notes_top'), data.get('notes_heart'), data.get('notes_base')
        ))
        conn.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/api/admin/products/<int:id>/edit', methods=['POST'])
def edit_product(id):
    data = request.form
    image_file = request.files.get('image')
    
    sizes_input = request.form.getlist('sizes[]')
    prices_input = request.form.getlist('prices[]')
    sizes_data = []
    min_price = 0
    
    if sizes_input and prices_input:
        for i in range(len(sizes_input)):
            size_name = sizes_input[i].strip()
            if not size_name:
                continue
            try:
                size_price = int(prices_input[i])
            except:
                size_price = 0
            sizes_data.append({"size": size_name, "price": size_price})
            if min_price == 0 or size_price < min_price:
                min_price = size_price

    if not sizes_data:
        min_price = 0
        sizes_data = [{"size": "50ml", "price": min_price}]
        
    sizes_json = json.dumps(sizes_data)

    with get_db() as conn:
        if image_file and image_file.filename != '':
            filename = image_file.filename
            filepath = os.path.join(app.static_folder, 'assets', 'images', filename)
            image_file.save(filepath)
            image_path = f"assets/images/{filename}"
            conn.execute('''
                UPDATE products 
                SET name=?, category=?, price=?, old_price=?, image=?, sizes=?, description=?, notes_top=?, notes_heart=?, notes_base=?
                WHERE id=?
            ''', (
                data.get('name'), data.get('category'), min_price,
                data.get('old_price') or None, image_path, sizes_json,
                data.get('description'), data.get('notes_top'), data.get('notes_heart'), data.get('notes_base'),
                id
            ))
        else:
            conn.execute('''
                UPDATE products 
                SET name=?, category=?, price=?, old_price=?, sizes=?, description=?, notes_top=?, notes_heart=?, notes_base=?
                WHERE id=?
            ''', (
                data.get('name'), data.get('category'), min_price,
                data.get('old_price') or None, sizes_json,
                data.get('description'), data.get('notes_top'), data.get('notes_heart'), data.get('notes_base'),
                id
            ))
        conn.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/api/admin/products/<int:id>', methods=['POST'])
def delete_product(id):
    with get_db() as conn:
        conn.execute('DELETE FROM products WHERE id = ?', (id,))
        conn.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/api/admin/orders/<int:id>/status', methods=['POST'])
def update_order_status(id):
    status = request.form.get('status')
    with get_db() as conn:
        conn.execute('UPDATE orders SET status = ? WHERE id = ?', (status, id))
        conn.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/api/admin/settings', methods=['POST'])
def update_settings():
    whatsapp = request.form.get('whatsapp')
    with get_db() as conn:
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('whatsapp', ?)", (whatsapp,))
        conn.commit()
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True, port=8080)
