import os
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

db = SQLAlchemy()

def init_db(app):
    """Inicializa la base de datos con la app Flask"""
    database_url = os.environ.get('DATABASE_URL')

    # Si no hay DATABASE_URL, usar SQLite local
    is_sqlite = False
    if not database_url:
        database_url = 'sqlite:///pacientes.db'
        is_sqlite = True
        print("🏠 Usando SQLite LOCAL")
    else:
        # PostgreSQL en Render
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        print("☁️ Usando PostgreSQL en Render")

    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    with app.app_context():
        # Sintaxis compatible: SQLite vs PostgreSQL
        pk_type = "INTEGER PRIMARY KEY AUTOINCREMENT" if is_sqlite else "SERIAL PRIMARY KEY"

        # Crear tablas manualmente con SQL
        db.session.execute(text(f'''
            CREATE TABLE IF NOT EXISTS usuarios (
                id {pk_type},
                nombre TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password BYTEA NOT NULL,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                test_inicial_completado INTEGER DEFAULT 0,
                puntaje_atencion_inicial INTEGER,
                puntaje_claridad_inicial INTEGER,
                puntaje_reparacion_inicial INTEGER,
                semana_actual INTEGER DEFAULT 1,
                sesiones_completadas INTEGER DEFAULT 0,
                test_final_completado INTEGER DEFAULT 0,
                puntaje_atencion_final INTEGER,
                puntaje_claridad_final INTEGER,
                puntaje_reparacion_final INTEGER
            )
        '''))
        
        db.session.execute(text(f'''
            CREATE TABLE IF NOT EXISTS evaluaciones (
                id {pk_type},
                usuario_id INTEGER REFERENCES usuarios(id),
                tipo TEXT NOT NULL,
                atencion_puntaje INTEGER,
                claridad_puntaje INTEGER,
                reparacion_puntaje INTEGER,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        '''))
        
        db.session.execute(text(f'''
            CREATE TABLE IF NOT EXISTS sesiones (
                id {pk_type},
                usuario_id INTEGER REFERENCES usuarios(id),
                sesion_numero INTEGER,
                ejercicio_numero INTEGER,
                mensaje_usuario TEXT,
                respuesta_annie TEXT,
                sentiment_score REAL,
                risk_level TEXT,
                fase TEXT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                emocion TEXT
            )
        '''))

        db.session.execute(text(f'''
            CREATE TABLE IF NOT EXISTS ml_features (
                id {pk_type},
                usuario_id INTEGER REFERENCES usuarios(id),
                sesion_id INTEGER REFERENCES sesiones(id),
                tmms_atencion INTEGER,
                tmms_claridad INTEGER,
                tmms_reparacion INTEGER,
                sentiment_score REAL,
                sentiment_cambio REAL,
                sentiment_media_3d REAL,
                sentiment_min_3d REAL,
                sentiment_deterioro_3d REAL,
                longitud_mensaje INTEGER,
                longitud_cambio INTEGER,
                longitud_media_3d REAL,
                palabras_crisis INTEGER,
                palabras_crisis_sum_3d INTEGER,
                sesiones_completadas INTEGER,
                dias_sin_conectar INTEGER,
                respuestas_cortas_consecutivas INTEGER,
                dia INTEGER,
                rf_risk_level TEXT,
                rf_probability REAL,
                rf_action TEXT,
                alerta_admin BOOLEAN DEFAULT FALSE,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        '''))

        db.session.commit()
        print("✅ Tablas creadas/verificadas")

def test_connection():
    """Prueba la conexión a la base de datos"""
    try:
        db.session.execute(text('SELECT 1'))
        return {
            "status": "success",
            "message": "Conexión exitosa"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


# ==================== MODELOS SQLALCHEMY ====================

class Usuario(db.Model):
    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.Text, nullable=False)
    email = db.Column(db.Text, unique=True, nullable=False)
    password = db.Column(db.LargeBinary, nullable=False)
    fecha_registro = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    test_inicial_completado = db.Column(db.Integer, default=0)
    puntaje_atencion_inicial = db.Column(db.Integer)
    puntaje_claridad_inicial = db.Column(db.Integer)
    puntaje_reparacion_inicial = db.Column(db.Integer)
    semana_actual = db.Column(db.Integer, default=1)
    sesiones_completadas = db.Column(db.Integer, default=0)
    test_final_completado = db.Column(db.Integer, default=0)
    puntaje_atencion_final = db.Column(db.Integer)
    puntaje_claridad_final = db.Column(db.Integer)
    puntaje_reparacion_final = db.Column(db.Integer)


class TMMS(db.Model):
    __tablename__ = 'evaluaciones'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column('usuario_id', db.Integer, db.ForeignKey('usuarios.id'))
    tipo = db.Column(db.Text, nullable=False)
    atencion_score = db.Column('atencion_puntaje', db.Integer)
    claridad_score = db.Column('claridad_puntaje', db.Integer)
    reparacion_score = db.Column('reparacion_puntaje', db.Integer)
    fecha = db.Column(db.DateTime, server_default=db.func.current_timestamp())


class Sesion(db.Model):
    __tablename__ = 'sesiones'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column('usuario_id', db.Integer, db.ForeignKey('usuarios.id'))
    sesion_numero = db.Column(db.Integer)
    ejercicio_numero = db.Column(db.Integer)
    mensaje_usuario = db.Column(db.Text)
    respuesta_annie = db.Column(db.Text)
    sentiment_score = db.Column(db.Float)
    risk_level = db.Column(db.Text)
    fase = db.Column(db.Text)
    fecha = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    emocion = db.Column(db.Text)
    intensidad_emocional = db.Column(db.Integer)  # NUEVO: Intensidad 1-10
    pensamiento_asociado = db.Column(db.Text)  # NUEVO: Pensamientos del usuario

    # Propiedades para compatibilidad con feature_extractor
    @property
    def mensaje(self):
        return self.mensaje_usuario

    @property
    def timestamp(self):
        return self.fecha


# Alias para compatibilidad
Mensaje = Sesion


class MLFeatures(db.Model):
    __tablename__ = 'ml_features'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column('usuario_id', db.Integer, db.ForeignKey('usuarios.id'))
    sesion_id = db.Column(db.Integer, db.ForeignKey('sesiones.id'))
    tmms_atencion = db.Column(db.Integer)
    tmms_claridad = db.Column(db.Integer)
    tmms_reparacion = db.Column(db.Integer)
    sentiment_score = db.Column(db.Float)
    sentiment_cambio = db.Column(db.Float)
    sentiment_media_3d = db.Column(db.Float)
    sentiment_min_3d = db.Column(db.Float)
    sentiment_deterioro_3d = db.Column(db.Float)
    longitud_mensaje = db.Column(db.Integer)
    longitud_cambio = db.Column(db.Integer)
    longitud_media_3d = db.Column(db.Float)
    palabras_crisis = db.Column(db.Integer)
    palabras_crisis_sum_3d = db.Column(db.Integer)
    sesiones_completadas = db.Column(db.Integer)
    dias_sin_conectar = db.Column(db.Integer)
    respuestas_cortas_consecutivas = db.Column(db.Integer)
    dia = db.Column(db.Integer)
    rf_risk_level = db.Column(db.Text)
    rf_probability = db.Column(db.Float)
    rf_action = db.Column(db.Text)
    alerta_admin = db.Column(db.Boolean, default=False)
    fecha = db.Column(db.DateTime, server_default=db.func.current_timestamp())