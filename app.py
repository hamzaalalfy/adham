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

# --- Auth Decorator ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session:
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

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
            result.append({
                'id': p['id'],
                'name': p['name'],
                'category': p['category'],
                'price': p['price'],
                'oldPrice': p['old_price'],
                'image': p['image'],
                'badges': p['badges'].split(',') if p['badges'] else [],
                'sizes': p['sizes'].split(',') if p['sizes'] else [],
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

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            error = "بيانات الدخول غير صحيحة"
    return render_template('admin/login.html', error=error)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    with get_db() as conn:
        products = conn.execute('SELECT * FROM products').fetchall()
        orders = conn.execute('SELECT * FROM orders ORDER BY created_at DESC').fetchall()
        settings = conn.execute('SELECT * FROM settings').fetchall()
        settings_dict = {s['key']: s['value'] for s in settings}
    return render_template('admin/dashboard.html', products=products, orders=orders, settings=settings_dict)

# --- Admin APIs ---
@app.route('/api/admin/products', methods=['POST'])
@login_required
def add_product():
    data = request.form
    image_file = request.files.get('image')
    image_path = 'assets/images/default.jpg'
    
    if image_file:
        filename = image_file.filename
        filepath = os.path.join(app.static_folder, 'assets', 'images', filename)
        image_file.save(filepath)
        image_path = f"assets/images/{filename}"

    with get_db() as conn:
        conn.execute('''
            INSERT INTO products (name, category, price, old_price, image, badges, sizes, rating, description, notes_top, notes_heart, notes_base)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('name'), data.get('category'), data.get('price'),
            data.get('old_price') or None, image_path, data.get('badges', ''),
            data.get('sizes', '50ml,100ml'), 5.0, data.get('description'),
            data.get('notes_top'), data.get('notes_heart'), data.get('notes_base')
        ))
        conn.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/api/admin/products/<int:id>', methods=['POST'])
@login_required
def delete_product(id):
    with get_db() as conn:
        conn.execute('DELETE FROM products WHERE id = ?', (id,))
        conn.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/api/admin/orders/<int:id>/status', methods=['POST'])
@login_required
def update_order_status(id):
    status = request.form.get('status')
    with get_db() as conn:
        conn.execute('UPDATE orders SET status = ? WHERE id = ?', (status, id))
        conn.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/api/admin/settings', methods=['POST'])
@login_required
def update_settings():
    whatsapp = request.form.get('whatsapp')
    with get_db() as conn:
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('whatsapp', ?)", (whatsapp,))
        conn.commit()
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True, port=8080)
