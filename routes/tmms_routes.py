from flask import Blueprint, request, jsonify
from database.db import db
from sqlalchemy import text
from models.tmms_classifier import TMSSClassifier
from datetime import datetime

tmms_bp = Blueprint('tmms', __name__)
classifier = TMSSClassifier()

def reset_postgres_sequence(table_name, id_column='id'):
    """
    Resetea la secuencia de auto-incremento en PostgreSQL.
    En SQLite no hace nada (SQLite maneja esto automáticamente).
    """
    try:
        # Detectar si es PostgreSQL
        if db.engine.url.drivername == 'postgresql':
            sql = text(f"""
                SELECT setval(
                    pg_get_serial_sequence('{table_name}', '{id_column}'),
                    COALESCE((SELECT MAX({id_column}) FROM {table_name}), 0) + 1,
                    false
                )
            """)
            db.session.execute(sql)
            db.session.commit()
            print(f"[SEQUENCE] Secuencia de {table_name} reseteada correctamente")
            return True
    except Exception as e:
        print(f"[SEQUENCE] Error al resetear secuencia de {table_name}: {e}")
        return False

@tmms_bp.route('/initial', methods=['POST'])
def tmms_initial():
    data = request.json
    user_id = data.get('user_id')
    respuestas = data.get('respuestas')
    
    if not user_id or not respuestas or len(respuestas) != 24:
        return jsonify({"error": "Datos incompletos"}), 400
    
    resultado = classifier.clasificar(respuestas)
    
    try:
        # Guardar en evaluaciones
        db.session.execute(
            text('''INSERT INTO evaluaciones 
                (usuario_id, tipo, atencion_puntaje, claridad_puntaje, reparacion_puntaje, fecha)
                VALUES (:user_id, 'inicial', :atencion, :claridad, :reparacion, :fecha)'''),
            {
                'user_id': user_id,
                'atencion': resultado['atencion_puntaje'],
                'claridad': resultado['claridad_puntaje'],
                'reparacion': resultado['reparacion_puntaje'],
                'fecha': datetime.now()
            }
        )
        
        # Actualizar usuarios
        db.session.execute(
            text('''UPDATE usuarios 
                SET test_inicial_completado = 1,
                    puntaje_atencion_inicial = :atencion,
                    puntaje_claridad_inicial = :claridad,
                    puntaje_reparacion_inicial = :reparacion
                WHERE id = :user_id'''),
            {
                'atencion': resultado['atencion_puntaje'],
                'claridad': resultado['claridad_puntaje'],
                'reparacion': resultado['reparacion_puntaje'],
                'user_id': user_id
            }
        )
        
        db.session.commit()

        # Resetear secuencia en PostgreSQL (en SQLite no hace nada)
        reset_postgres_sequence('evaluaciones', 'id')

        return jsonify(resultado), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@tmms_bp.route('/check-completed', methods=['GET'])
def check_test_completado():
    """
    Verifica si el usuario ya completó el test inicial
    Usado para evitar que el usuario vea el test de nuevo si ya lo completó
    """
    user_id = request.args.get('user_id')

    if not user_id:
        return jsonify({"error": "user_id requerido"}), 400

    try:
        result = db.session.execute(
            text('SELECT test_inicial_completado FROM usuarios WHERE id = :user_id'),
            {'user_id': user_id}
        )
        usuario = result.fetchone()

        if usuario is None:
            return jsonify({"error": "Usuario no encontrado"}), 404

        return jsonify({
            "test_completado": usuario[0] == 1
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@tmms_bp.route('/check/<int:user_id>', methods=['GET'])
def check_test_inicial(user_id):
    try:
        result = db.session.execute(
            text('''SELECT test_inicial_completado, semana_actual, sesiones_completadas,
                    puntaje_atencion_inicial, puntaje_claridad_inicial, puntaje_reparacion_inicial
                FROM usuarios WHERE id = :user_id'''),
            {'user_id': user_id}
        )
        usuario = result.fetchone()
        
        if usuario is None:
            return jsonify({"error": "Usuario no encontrado"}), 404
        
        response_data = {
            "tiene_test_inicial": usuario[0] == 1,
            "semana_actual": usuario[1] if usuario[1] else 1,
            "sesiones_completadas": usuario[2] if usuario[2] else 0
        }
        
        # Agregar puntajes si completó el test
        if usuario[0] == 1:
            response_data["puntajes_iniciales"] = {
                "atencion": usuario[3] or 0,
                "claridad": usuario[4] or 0,
                "reparacion": usuario[5] or 0
            }
        
        return jsonify(response_data), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@tmms_bp.route('/final', methods=['POST'])
def tmms_final():
    data = request.json
    user_id = data.get('user_id')
    respuestas = data.get('respuestas')
    
    if not user_id or not respuestas or len(respuestas) != 24:
        return jsonify({"error": "Datos incompletos"}), 400
    
    resultado = classifier.clasificar(respuestas)
    
    try:
        # Guardar en evaluaciones
        db.session.execute(
            text('''INSERT INTO evaluaciones 
                (usuario_id, tipo, atencion_puntaje, claridad_puntaje, reparacion_puntaje, fecha)
                VALUES (:user_id, 'final', :atencion, :claridad, :reparacion, :fecha)'''),
            {
                'user_id': user_id,
                'atencion': resultado['atencion_puntaje'],
                'claridad': resultado['claridad_puntaje'],
                'reparacion': resultado['reparacion_puntaje'],
                'fecha': datetime.now()
            }
        )
        
        # Actualizar usuarios
        db.session.execute(
            text('''UPDATE usuarios
                SET test_final_completado = 1,
                    puntaje_atencion_final = :atencion,
                    puntaje_claridad_final = :claridad,
                    puntaje_reparacion_final = :reparacion
                WHERE id = :user_id'''),
            {
                'atencion': resultado['atencion_puntaje'],
                'claridad': resultado['claridad_puntaje'],
                'reparacion': resultado['reparacion_puntaje'],
                'user_id': user_id
            }
        )

        db.session.commit()

        # Resetear secuencia en PostgreSQL (en SQLite no hace nada)
        reset_postgres_sequence('evaluaciones', 'id')

        # ==================== OBTENER PUNTAJES INICIALES PARA MENSAJE ====================
        puntajes = db.session.execute(
            text('''SELECT puntaje_atencion_inicial, puntaje_claridad_inicial,
                    puntaje_reparacion_inicial
                    FROM usuarios WHERE id = :user_id'''),
            {'user_id': user_id}
        ).fetchone()

        if puntajes:
            inicial_total = (puntajes[0] or 0) + (puntajes[1] or 0) + (puntajes[2] or 0)
            final_total = resultado['atencion_puntaje'] + resultado['claridad_puntaje'] + resultado['reparacion_puntaje']
            mejora = final_total - inicial_total
            porcentaje = round((mejora / inicial_total * 100), 1) if inicial_total > 0 else 0

            # ==================== MENSAJE DE AGRADECIMIENTO POST-TEST ====================
            mensaje_agradecimiento = f"""

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Terminaste. Y no solo completaste un programa.

Creciste {'+' if mejora > 0 else ''}{mejora} puntos en inteligencia emocional.

Aprendiste a identificar lo que sientes.
A entender de dónde viene.
Y a manejarlo cuando se pone difícil.

Eso no es poco. Eso es enorme.

Mucha gente vive toda su vida sin entender sus emociones.
Tú lo lograste en 4 semanas.

Gracias por confiar en este proceso.
Gracias por ser sincero conmigo.
Gracias por hacer el trabajo, incluso cuando fue difícil.

Lo que aprendiste aquí no se olvida.
Está en ti ahora. Para siempre.

Úsalo bien. Compártelo. Ayuda a otros.

Ha sido un honor acompañarte.

Con cariño,
Annie 💙

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Este estudio ha concluido.
Puedes cerrar sesión cuando estés listo.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

            resultado['mensaje_final'] = mensaje_agradecimiento
            resultado['tmms_inicial'] = inicial_total
            resultado['tmms_final'] = final_total
            resultado['mejora'] = mejora
            resultado['porcentaje_mejora'] = porcentaje

        return jsonify(resultado), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@tmms_bp.route('/progreso/<int:user_id>', methods=['GET'])
def obtener_progreso(user_id):
    try:
        result = db.session.execute(
            text('''SELECT 
                test_inicial_completado, puntaje_atencion_inicial,
                puntaje_claridad_inicial, puntaje_reparacion_inicial,
                test_final_completado, puntaje_atencion_final,
                puntaje_claridad_final, puntaje_reparacion_final,
                semana_actual, sesiones_completadas
                FROM usuarios WHERE id = :user_id'''),
            {'user_id': user_id}
        )
        usuario = result.fetchone()
        
        if usuario is None:
            return jsonify({"error": "Usuario no encontrado"}), 404
        
        progreso = {
            "test_inicial_completado": usuario[0] == 1,
            "test_final_completado": usuario[4] == 1,
            "semana_actual": usuario[8],
            "sesiones_completadas": usuario[9],
            "puntajes_iniciales": {
                "atencion": usuario[1],
                "claridad": usuario[2],
                "reparacion": usuario[3]
            }
        }
        
        if usuario[4] == 1:
            progreso["puntajes_finales"] = {
                "atencion": usuario[5],
                "claridad": usuario[6],
                "reparacion": usuario[7]
            }
            progreso["mejora"] = {
                "atencion": usuario[5] - usuario[1],
                "claridad": usuario[6] - usuario[2],
                "reparacion": usuario[7] - usuario[3]
            }
        
        return jsonify(progreso), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500