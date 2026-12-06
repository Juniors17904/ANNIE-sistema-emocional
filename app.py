import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from database.db import test_connection, db, init_db
from routes.auth_routes import auth_bp
from routes.tmms_routes import tmms_bp
from routes.session_routes import session_bp
from routes.admin_routes import admin_bp

app = Flask(__name__, static_folder='frontend')
app.secret_key = os.getenv('SECRET_KEY', 'cambia-esta-clave')  # Para sesiones de admin (definir en .env)
CORS(app, supports_credentials=True)  # Permitir cookies de sesión

# ✅ INICIALIZAR BASE DE DATOS
init_db(app)

# Registrar rutas
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(tmms_bp, url_prefix='/tmms')
app.register_blueprint(session_bp, url_prefix='/session')
app.register_blueprint(admin_bp, url_prefix='/admin')

@app.route('/')
def home():
    return send_from_directory('frontend', 'login.html')

@app.route('/tmms-test.html')
def tmms_test():
    return send_from_directory('frontend', 'tmms-test.html')

@app.route('/session.html')
def session():
    return send_from_directory('frontend', 'session.html')

@app.route('/css/<path:filename>')
def serve_css(filename):
    return send_from_directory('frontend/css', filename)

@app.route('/js/<path:filename>')
def serve_js(filename):
    return send_from_directory('frontend/js', filename)

@app.route('/test-db')
def test_db():
    resultado = test_connection()
    return jsonify(resultado)

if __name__ == '__main__':
    app.run(debug=True, port=5000)