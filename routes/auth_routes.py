import os
from flask import Blueprint, request, jsonify, session
import bcrypt
from database.db import db
from sqlalchemy import text

auth_bp = Blueprint('auth', __name__)

# Credenciales del admin
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@ejemplo.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")  # definir en .env

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    nombre = data.get('nombre')
    email = data.get('email')
    password = data.get('password')
    
    if not nombre or not email or not password:
        return jsonify({"error": "Faltan datos"}), 400
    
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    try:
        db.session.execute(
            text('INSERT INTO usuarios (nombre, email, password) VALUES (:nombre, :email, :password)'),
            {'nombre': nombre, 'email': email, 'password': password_hash}
        )
        db.session.commit()

        # Obtener el ID del usuario recién creado (compatible con SQLite y PostgreSQL)
        if db.engine.url.drivername == 'postgresql':
            result = db.session.execute(text('SELECT lastval()'))
        else:  # SQLite
            result = db.session.execute(text('SELECT last_insert_rowid()'))
        user_id = result.fetchone()[0]
        
        return jsonify({
            "message": "Usuario registrado",
            "user_id": user_id
        }), 201
    except Exception as e:
        db.session.rollback()
        if 'unique constraint' in str(e).lower():
            return jsonify({"error": "Email ya existe"}), 400
        return jsonify({"error": str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"error": "Faltan datos"}), 400

    # VERIFICAR SI ES ADMIN
    if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
        session['admin_logged_in'] = True
        session.permanent = True
        print(f"[AUTH LOGIN] Admin login exitoso. Session: {session}")
        return jsonify({
            "message": "Login exitoso",
            "is_admin": True,
            "nombre": "Administrador"
        })

    # Si no es admin, verificar usuario normal
    result = db.session.execute(
        text('SELECT * FROM usuarios WHERE email = :email'),
        {'email': email}
    )
    user = result.fetchone()
    print(f"DEBUG USER: {user}")
    print(f"DEBUG USER[0]: {user[0] if user else 'None'}")

    if user:
        password_guardado = user[3]  # índice 3 es password

        # Convertir memoryview a bytes (PostgreSQL)
        if isinstance(password_guardado, memoryview):
            password_guardado = bytes(password_guardado)

        if isinstance(password_guardado, str) and not password_guardado.startswith('$2b$'):
            if password == password_guardado:
                return jsonify({
                    "message": "Login exitoso",
                    "user_id": user[0],
                    "nombre": user[1],
                    "is_admin": False,
                    "advertencia": "Tu contraseña no está encriptada."
                })
        else:
            if isinstance(password_guardado, str):
                password_guardado = password_guardado.encode('utf-8')

            if bcrypt.checkpw(password.encode('utf-8'), password_guardado):
                return jsonify({
                    "message": "Login exitoso",
                    "user_id": user[0],
                    "nombre": user[1],
                    "is_admin": False
                })

        return jsonify({"error": "Credenciales incorrectas"}), 401

    return jsonify({"error": "Credenciales incorrectas"}), 401

@auth_bp.route('/user/<int:user_id>', methods=['GET'])
def get_user_info(user_id):
    try:
        result = db.session.execute(
            text('SELECT nombre, email, fecha_registro, sesiones_completadas FROM usuarios WHERE id = :user_id'),
            {'user_id': user_id}
        )
        user = result.fetchone()
        
        if user:
            return jsonify({
                'nombre': user[0],
                'email': user[1],
                'fecha_registro': str(user[2]),
                'sesiones_completadas': user[3] or 0
            }), 200
        else:
            return jsonify({'error': 'Usuario no encontrado'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500