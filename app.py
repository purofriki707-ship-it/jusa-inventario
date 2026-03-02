from flask import Flask, jsonify, request, send_from_directory
import sqlite3
import os

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jusa.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    db.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        );
        CREATE TABLE IF NOT EXISTS hierros (
            id TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            tipo TEXT,
            categoria TEXT,
            dimensiones TEXT,
            unidad TEXT,
            stock REAL DEFAULT 0,
            stockMin REAL DEFAULT 0,
            proveedor TEXT,
            notas TEXT
        );
        CREATE TABLE IF NOT EXISTS almacen (
            id TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            categoria TEXT,
            referencia TEXT,
            ubicacion TEXT,
            unidad TEXT,
            stock REAL DEFAULT 0,
            stockMin REAL DEFAULT 0,
            notas TEXT
        );
        CREATE TABLE IF NOT EXISTS historial (
            id TEXT PRIMARY KEY,
            fecha TEXT,
            hora TEXT,
            ts INTEGER,
            seccion TEXT,
            producto TEXT,
            tipo TEXT,
            cantidad REAL,
            stockAntes REAL,
            stockDespues REAL,
            usuario TEXT
        );
    ''')
    cursor = db.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        db.execute("INSERT INTO users VALUES ('Julio', 'Julio123', 'admin')")
        db.commit()
    db.close()

init_db()

@app.route('/')
def index():
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), 'index.html')

# ── AUTH ────────────────────────────────────────
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE LOWER(username)=LOWER(?)', (data['username'],)).fetchone()
    db.close()
    if not user or user['password'] != data['password']:
        return jsonify({'error': 'Credenciales incorrectas'}), 401
    return jsonify({'username': user['username'], 'role': user['role']})

# ── USERS ───────────────────────────────────────
@app.route('/api/users', methods=['GET'])
def get_users():
    db = get_db()
    users = db.execute('SELECT username, role FROM users').fetchall()
    db.close()
    return jsonify([dict(u) for u in users])

@app.route('/api/users', methods=['POST'])
def add_user():
    data = request.json
    db = get_db()
    try:
        db.execute('INSERT INTO users VALUES (?, ?, ?)', (data['username'], data['password'], data['role']))
        db.commit()
        db.close()
        return jsonify({'ok': True})
    except sqlite3.IntegrityError:
        db.close()
        return jsonify({'error': 'Usuario ya existe'}), 400

@app.route('/api/users/<username>', methods=['DELETE'])
def delete_user(username):
    db = get_db()
    db.execute('DELETE FROM users WHERE username=?', (username,))
    db.commit()
    db.close()
    return jsonify({'ok': True})

@app.route('/api/users/<username>/password', methods=['PUT'])
def change_password(username):
    data = request.json
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()
    if not user or user['password'] != data['currentPassword']:
        db.close()
        return jsonify({'error': 'Contraseña incorrecta'}), 401
    db.execute('UPDATE users SET password=? WHERE username=?', (data['newPassword'], username))
    db.commit()
    db.close()
    return jsonify({'ok': True})

# ── HIERROS ─────────────────────────────────────
@app.route('/api/hierros', methods=['GET'])
def get_hierros():
    db = get_db()
    items = db.execute('SELECT * FROM hierros').fetchall()
    db.close()
    return jsonify([dict(i) for i in items])

@app.route('/api/hierros', methods=['POST'])
def add_hierro():
    d = request.json
    db = get_db()
    db.execute('INSERT INTO hierros VALUES (?,?,?,?,?,?,?,?,?,?)',
        (d.get('id'), d.get('nombre'), d.get('tipo'), d.get('categoria'),
         d.get('dimensiones'), d.get('unidad'), d.get('stock',0),
         d.get('stockMin',0), d.get('proveedor'), d.get('notas')))
    db.commit()
    db.close()
    return jsonify({'ok': True})

@app.route('/api/hierros/<item_id>', methods=['PUT'])
def update_hierro(item_id):
    d = request.json
    db = get_db()
    db.execute('UPDATE hierros SET nombre=?,tipo=?,categoria=?,dimensiones=?,unidad=?,stock=?,stockMin=?,proveedor=?,notas=? WHERE id=?',
        (d.get('nombre'), d.get('tipo'), d.get('categoria'), d.get('dimensiones'),
         d.get('unidad'), d.get('stock',0), d.get('stockMin',0),
         d.get('proveedor'), d.get('notas'), item_id))
    db.commit()
    db.close()
    return jsonify({'ok': True})

@app.route('/api/hierros/<item_id>', methods=['DELETE'])
def delete_hierro(item_id):
    db = get_db()
    db.execute('DELETE FROM hierros WHERE id=?', (item_id,))
    db.commit()
    db.close()
    return jsonify({'ok': True})

# ── ALMACEN ─────────────────────────────────────
@app.route('/api/almacen', methods=['GET'])
def get_almacen():
    db = get_db()
    items = db.execute('SELECT * FROM almacen').fetchall()
    db.close()
    return jsonify([dict(i) for i in items])

@app.route('/api/almacen', methods=['POST'])
def add_almacen():
    d = request.json
    db = get_db()
    db.execute('INSERT INTO almacen VALUES (?,?,?,?,?,?,?,?,?)',
        (d.get('id'), d.get('nombre'), d.get('categoria'), d.get('referencia'),
         d.get('ubicacion'), d.get('unidad'), d.get('stock',0),
         d.get('stockMin',0), d.get('notas')))
    db.commit()
    db.close()
    return jsonify({'ok': True})

@app.route('/api/almacen/<item_id>', methods=['PUT'])
def update_almacen(item_id):
    d = request.json
    db = get_db()
    db.execute('UPDATE almacen SET nombre=?,categoria=?,referencia=?,ubicacion=?,unidad=?,stock=?,stockMin=?,notas=? WHERE id=?',
        (d.get('nombre'), d.get('categoria'), d.get('referencia'), d.get('ubicacion'),
         d.get('unidad'), d.get('stock',0), d.get('stockMin',0),
         d.get('notas'), item_id))
    db.commit()
    db.close()
    return jsonify({'ok': True})

@app.route('/api/almacen/<item_id>', methods=['DELETE'])
def delete_almacen(item_id):
    db = get_db()
    db.execute('DELETE FROM almacen WHERE id=?', (item_id,))
    db.commit()
    db.close()
    return jsonify({'ok': True})

# ── HISTORIAL ───────────────────────────────────
@app.route('/api/historial', methods=['GET'])
def get_historial():
    db = get_db()
    items = db.execute('SELECT * FROM historial ORDER BY ts DESC LIMIT 1000').fetchall()
    db.close()
    return jsonify([dict(i) for i in items])

@app.route('/api/historial', methods=['POST'])
def add_historial():
    d = request.json
    db = get_db()
    db.execute('INSERT INTO historial VALUES (?,?,?,?,?,?,?,?,?,?,?)',
        (d.get('id'), d.get('fecha'), d.get('hora'), d.get('ts'),
         d.get('seccion'), d.get('producto'), d.get('tipo'),
         d.get('cantidad'), d.get('stockAntes'), d.get('stockDespues'), d.get('usuario')))
    db.commit()
    db.close()
    return jsonify({'ok': True})

@app.route('/api/historial', methods=['DELETE'])
def clear_historial():
    db = get_db()
    db.execute('DELETE FROM historial')
    db.commit()
    db.close()
    return jsonify({'ok': True})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False)
