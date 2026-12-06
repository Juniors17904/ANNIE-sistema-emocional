"""
Rutas para el panel de administración
Monitoreo de usuarios en riesgo con Random Forest
"""
import os
from flask import Blueprint, jsonify, request, send_from_directory, session, redirect, url_for
from database.db import db, Usuario, MLFeatures, Sesion, TMMS
from sqlalchemy import desc, func, text
from datetime import datetime, timedelta
from functools import wraps

admin_bp = Blueprint('admin', __name__)

# Credenciales de admin (hardcoded por seguridad)
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@ejemplo.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")  # definir en .env

def reset_postgres_sequence(table_name, id_column='id'):
    """
    Resetea la secuencia de auto-incremento en PostgreSQL.
    En SQLite no hace nada (SQLite maneja esto automáticamente).
    """
    try:
        # Detectar si es PostgreSQL
        if db.engine.url.drivername == 'postgresql':
            sequence_name = f"{table_name}_{id_column}_seq"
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
        # No fallar si hay error, solo loguearlo
        return False

def admin_required(f):
    """Decorador para proteger rutas admin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        print(f"[ADMIN_REQUIRED] Verificando sesión: {session}")
        print(f"[ADMIN_REQUIRED] admin_logged_in: {session.get('admin_logged_in')}")
        if not session.get('admin_logged_in'):
            # Si es una petición de API, devolver JSON
            if request.path.startswith('/admin/api/'):
                return jsonify({
                    'status': 'error',
                    'message': 'No autorizado. Inicia sesión primero.'
                }), 401
            # Si es una página HTML, redirigir a login principal
            else:
                return redirect('/')
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/api/logout', methods=['POST'])
def admin_logout():
    """Endpoint de logout para admin"""
    session.pop('admin_logged_in', None)
    return jsonify({
        'status': 'success',
        'message': 'Logout exitoso'
    })

@admin_bp.route('/dashboard')
@admin_required
def admin_dashboard():
    """Sirve el panel de administración (protegido)"""
    print(f"[ADMIN DASHBOARD] Session data: {session}")
    print(f"[ADMIN DASHBOARD] Admin logged in: {session.get('admin_logged_in')}")
    import os
    frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')
    print(f"[ADMIN DASHBOARD] Frontend dir: {frontend_dir}")
    return send_from_directory(frontend_dir, 'admin.html')

@admin_bp.route('/api/stats', methods=['GET'])
@admin_required
def get_stats():
    """
    Obtiene estadísticas generales del sistema
    """
    try:
        # Total de usuarios
        total_usuarios = Usuario.query.count()

        # Obtener últimas predicciones de cada usuario
        subquery = db.session.query(
            MLFeatures.user_id,
            func.max(MLFeatures.id).label('max_id')
        ).group_by(MLFeatures.user_id).subquery()

        ultimas_predicciones = db.session.query(MLFeatures).join(
            subquery,
            (MLFeatures.id == subquery.c.max_id)
        ).all()

        # Contar por nivel de riesgo
        critico = sum(1 for p in ultimas_predicciones if p.rf_risk_level == 'CRÍTICO')
        alto = sum(1 for p in ultimas_predicciones if p.rf_risk_level == 'ALTO')
        moderado = sum(1 for p in ultimas_predicciones if p.rf_risk_level == 'MODERADO')
        bajo = sum(1 for p in ultimas_predicciones if p.rf_risk_level == 'BAJO')

        return jsonify({
            'status': 'success',
            'data': {
                'total_usuarios': total_usuarios,
                'usuarios_critico': critico,
                'usuarios_alto': alto,
                'usuarios_moderado': moderado,
                'usuarios_bajo': bajo
            }
        })

    except Exception as e:
        print(f"[ADMIN API] Error en stats: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@admin_bp.route('/api/usuarios', methods=['GET'])
@admin_required
def get_usuarios():
    """
    Obtiene lista de usuarios con su nivel de riesgo
    """
    try:
        filtro_riesgo = request.args.get('riesgo', 'TODOS')

        # Obtener últimas predicciones de cada usuario
        subquery = db.session.query(
            MLFeatures.user_id,
            func.max(MLFeatures.id).label('max_id')
        ).group_by(MLFeatures.user_id).subquery()

        ultimas_predicciones = db.session.query(
            MLFeatures,
            Usuario.nombre,
            Usuario.email
        ).join(
            subquery,
            (MLFeatures.id == subquery.c.max_id)
        ).join(
            Usuario,
            Usuario.id == MLFeatures.user_id
        ).all()

        # Preparar lista de usuarios
        usuarios_lista = []
        for pred, nombre, email in ultimas_predicciones:
            # Aplicar filtro
            if filtro_riesgo != 'TODOS' and pred.rf_risk_level != filtro_riesgo:
                continue

            # Obtener último mensaje
            ultimo_mensaje = Sesion.query.filter_by(
                user_id=pred.user_id
            ).order_by(desc(Sesion.fecha)).first()

            usuarios_lista.append({
                'id': pred.user_id,
                'nombre': nombre,
                'email': email,
                'risk_level': pred.rf_risk_level,
                'probability': round(pred.rf_probability * 100, 1),
                'ultimo_mensaje': ultimo_mensaje.mensaje_usuario[:50] + '...' if ultimo_mensaje and ultimo_mensaje.mensaje_usuario else 'Sin mensajes',
                'dias_sin_conectar': pred.dias_sin_conectar,
                'alerta_admin': pred.alerta_admin,
                'fecha_prediccion': pred.fecha.strftime('%Y-%m-%d %H:%M:%S')
            })

        # Ordenar por prioridad (más urgente primero):
        # 1. Alertas admin (True primero)
        # 2. Nivel de riesgo (CRÍTICO > ALTO > MODERADO > BAJO)
        # 3. Probabilidad (más alta primero)
        # 4. Días sin conectar (más días primero)
        orden_riesgo = {'CRÍTICO': 0, 'ALTO': 1, 'MODERADO': 2, 'BAJO': 3}
        usuarios_lista.sort(
            key=lambda x: (
                not x['alerta_admin'],  # False primero (alertas)
                orden_riesgo.get(x['risk_level'], 999),
                -x['probability'],  # Negativo para orden descendente
                -x['dias_sin_conectar']
            )
        )

        return jsonify({
            'status': 'success',
            'data': usuarios_lista
        })

    except Exception as e:
        print(f"[ADMIN API] Error en usuarios: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@admin_bp.route('/api/usuario/<int:user_id>/detalles', methods=['GET'])
@admin_required
def get_usuario_detalles(user_id):
    """
    Obtiene detalles completos de un usuario
    """
    try:
        # Información del usuario
        usuario = Usuario.query.get(user_id)
        if not usuario:
            return jsonify({
                'status': 'error',
                'message': 'Usuario no encontrado'
            }), 404

        # TMMS scores - buscar por TIPO en tabla evaluaciones
        tmms_inicial = TMMS.query.filter_by(user_id=user_id, tipo='inicial').first()
        tmms_final = TMMS.query.filter_by(user_id=user_id, tipo='final').first()

        # Construir datos TMMS de manera correcta
        tmms_data = None

        # Priorizar datos de tabla evaluaciones, luego tabla usuarios
        if tmms_inicial or usuario.test_inicial_completado:
            tmms_data = {
                'inicial': {
                    'atencion': tmms_inicial.atencion_score if tmms_inicial else usuario.puntaje_atencion_inicial,
                    'claridad': tmms_inicial.claridad_score if tmms_inicial else usuario.puntaje_claridad_inicial,
                    'reparacion': tmms_inicial.reparacion_score if tmms_inicial else usuario.puntaje_reparacion_inicial
                } if (tmms_inicial or usuario.test_inicial_completado) else None,
                'final': {
                    'atencion': tmms_final.atencion_score if tmms_final else usuario.puntaje_atencion_final,
                    'claridad': tmms_final.claridad_score if tmms_final else usuario.puntaje_claridad_final,
                    'reparacion': tmms_final.reparacion_score if tmms_final else usuario.puntaje_reparacion_final
                } if (tmms_final or usuario.test_final_completado) else None
            }

        # Últimas 10 predicciones
        predicciones = MLFeatures.query.filter_by(
            user_id=user_id
        ).order_by(desc(MLFeatures.fecha)).limit(10).all()

        # Últimas 10 sesiones
        sesiones = Sesion.query.filter_by(
            user_id=user_id
        ).order_by(desc(Sesion.fecha)).limit(10).all()

        # ==================== FEATURES ML PARA GRÁFICO RADAR ====================
        # Obtener última predicción para features
        ultima_pred = predicciones[0] if predicciones else None

        features_radar = None
        features_detallados = None

        if ultima_pred:
            # Normalizar TMMS (0-40 -> 0-100)
            tmms_norm = ((ultima_pred.tmms_atencion or 0) + (ultima_pred.tmms_claridad or 0) + (ultima_pred.tmms_reparacion or 0)) / 3 / 40 * 100

            # Normalizar Sentiment (-1 a +1 -> 0-100, donde 100 es positivo)
            sent_avg = (
                ((ultima_pred.sentiment_score or 0) + 1) / 2 * 100 +
                ((ultima_pred.sentiment_media_3d or 0) + 1) / 2 * 100
            ) / 2

            # Normalizar Mensajes (promedio últimos 3 mensajes, 0-400 -> 0-100)
            msg_avg = min((ultima_pred.longitud_media_3d or 0) / 400 * 100, 100)

            # Normalizar Palabras de Riesgo (0-10 palabras -> 0-100%, más palabras = más riesgo)
            crisis_val = min((ultima_pred.palabras_crisis or 0) * 10, 100)

            # Normalizar Comportamiento (días 0-30 -> 0-100, invertido)
            comportamiento_val = max(0, 100 - min((ultima_pred.dias_sin_conectar or 0), 30) / 30 * 100)

            # Normalizar Temporal (día semana 0-6 -> 0-100)
            temporal_val = (ultima_pred.dia or 0) / 6 * 100

            # 6 categorías para el radar
            features_radar = {
                'tmms': round(tmms_norm, 1),
                'sentiment': round(sent_avg, 1),
                'mensajes': round(msg_avg, 1),
                'crisis': round(crisis_val, 1),
                'comportamiento': round(comportamiento_val, 1),
                'temporal': round(temporal_val, 1)
            }

            # 16 features detallados para la tabla
            features_detallados = {
                'tmms_atencion': ultima_pred.tmms_atencion,
                'tmms_claridad': ultima_pred.tmms_claridad,
                'tmms_reparacion': ultima_pred.tmms_reparacion,
                'sentiment_score': round(ultima_pred.sentiment_score, 2) if ultima_pred.sentiment_score else 0,
                'sentiment_cambio': round(ultima_pred.sentiment_cambio, 2) if ultima_pred.sentiment_cambio else 0,
                'sentiment_media_3d': round(ultima_pred.sentiment_media_3d, 2) if ultima_pred.sentiment_media_3d else 0,
                'sentiment_min_3d': round(ultima_pred.sentiment_min_3d, 2) if ultima_pred.sentiment_min_3d else 0,
                'sentiment_deterioro_3d': round(ultima_pred.sentiment_deterioro_3d, 2) if ultima_pred.sentiment_deterioro_3d else 0,
                'longitud_mensaje': ultima_pred.longitud_mensaje,
                'longitud_cambio': round(ultima_pred.longitud_cambio, 2) if ultima_pred.longitud_cambio else 0,
                'longitud_media_3d': round(ultima_pred.longitud_media_3d, 2) if ultima_pred.longitud_media_3d else 0,
                'palabras_crisis': ultima_pred.palabras_crisis,
                'palabras_crisis_sum_3d': ultima_pred.palabras_crisis_sum_3d,
                'dias_sin_conectar': ultima_pred.dias_sin_conectar,
                'respuestas_cortas_consecutivas': ultima_pred.respuestas_cortas_consecutivas,
                'dia': ultima_pred.dia
            }

        # ==================== EVOLUCIÓN DEL USUARIO (8 SESIONES) ====================
        # Obtener todas las predicciones agrupadas por sesión
        from sqlalchemy import func

        evolucion_riesgo = []
        kpis = None

        # Obtener predicción por sesión (la última predicción de cada sesión)
        sesiones_predicciones = db.session.query(
            Sesion.sesion_numero,
            func.max(MLFeatures.rf_probability).label('max_prob'),
            func.avg(MLFeatures.sentiment_score).label('avg_sentiment')
        ).join(
            MLFeatures, Sesion.id == MLFeatures.sesion_id
        ).filter(
            Sesion.user_id == user_id
        ).group_by(
            Sesion.sesion_numero
        ).order_by(
            Sesion.sesion_numero
        ).all()

        # Construir array para gráfico de evolución
        for sesion in sesiones_predicciones:
            evolucion_riesgo.append({
                'sesion': sesion.sesion_numero,
                'probabilidad': round(sesion.max_prob * 100, 1) if sesion.max_prob else 0,
                'sentiment': round(sesion.avg_sentiment, 2) if sesion.avg_sentiment else 0
            })

        # Calcular KPIs si hay datos suficientes
        if tmms_data and evolucion_riesgo:
            # TMMS Delta
            tmms_inicial = tmms_data.get('inicial')
            tmms_final = tmms_data.get('final')

            tmms_total_inicial = 0
            tmms_total_final = 0
            delta_tmms = None
            porcentaje_mejora_tmms = None

            if tmms_inicial:
                tmms_total_inicial = (tmms_inicial.get('atencion', 0) +
                                     tmms_inicial.get('claridad', 0) +
                                     tmms_inicial.get('reparacion', 0))

            if tmms_final:
                tmms_total_final = (tmms_final.get('atencion', 0) +
                                   tmms_final.get('claridad', 0) +
                                   tmms_final.get('reparacion', 0))
                delta_tmms = tmms_total_final - tmms_total_inicial
                if tmms_total_inicial > 0:
                    porcentaje_mejora_tmms = round((delta_tmms / tmms_total_inicial) * 100, 1)

            # Riesgo Delta
            riesgo_inicial = evolucion_riesgo[0]['probabilidad'] if len(evolucion_riesgo) > 0 else 0
            riesgo_final = evolucion_riesgo[-1]['probabilidad'] if len(evolucion_riesgo) > 0 else 0
            delta_riesgo = riesgo_final - riesgo_inicial
            reduccion_puntos = abs(delta_riesgo) if delta_riesgo < 0 else 0

            # Sentiment Delta
            sentiment_inicial = evolucion_riesgo[0]['sentiment'] if len(evolucion_riesgo) > 0 else 0
            sentiment_final = evolucion_riesgo[-1]['sentiment'] if len(evolucion_riesgo) > 0 else 0
            delta_sentiment = sentiment_final - sentiment_inicial
            porcentaje_mejora_sentiment = None
            if sentiment_inicial != 0:
                porcentaje_mejora_sentiment = round((delta_sentiment / abs(sentiment_inicial)) * 100, 1)

            # Adherencia
            adherencia_porcentaje = round((usuario.sesiones_completadas / 8) * 100, 1)

            # Días desde registro
            from datetime import datetime
            dias_programa = (datetime.now() - usuario.fecha_registro).days if usuario.fecha_registro else 0

            # Construir KPIs
            kpis = {
                'tmms_inicial': tmms_total_inicial,
                'tmms_final': tmms_total_final,
                'delta_tmms': delta_tmms,
                'porcentaje_mejora_tmms': porcentaje_mejora_tmms,
                'riesgo_inicial': riesgo_inicial,
                'riesgo_final': riesgo_final,
                'delta_riesgo': round(delta_riesgo, 1),
                'reduccion_puntos': round(reduccion_puntos, 1),
                'sentiment_inicial': sentiment_inicial,
                'sentiment_final': sentiment_final,
                'delta_sentiment': round(delta_sentiment, 2),
                'porcentaje_mejora_sentiment': porcentaje_mejora_sentiment,
                'adherencia': usuario.sesiones_completadas,
                'adherencia_porcentaje': adherencia_porcentaje,
                'dias_programa': dias_programa
            }

        # Preparar respuesta
        detalles = {
            'usuario': {
                'id': usuario.id,
                'nombre': usuario.nombre,
                'email': usuario.email,
                'fecha_registro': usuario.fecha_registro.strftime('%Y-%m-%d'),
                'sesiones_completadas': usuario.sesiones_completadas
            },
            'tmms': tmms_data,
            'features_radar': features_radar,
            'features_detallados': features_detallados,
            'evolucion_riesgo': evolucion_riesgo,
            'kpis': kpis,
            'predicciones_recientes': [
                {
                    'fecha': p.fecha.strftime('%Y-%m-%d %H:%M') if p.fecha else 'Sin fecha',
                    'risk_level': p.rf_risk_level,
                    'probability': round(p.rf_probability * 100, 1),
                    'sentiment_score': round(p.sentiment_score, 2) if p.sentiment_score else None,
                    'palabras_crisis': p.palabras_crisis,
                    'dias_sin_conectar': p.dias_sin_conectar
                }
                for p in predicciones if p  # Filtrar predicciones None
            ],
            'sesiones_recientes': [
                {
                    'fecha': s.fecha.strftime('%Y-%m-%d %H:%M') if s.fecha else 'Sin fecha',
                    'sesion_numero': s.sesion_numero,
                    'ejercicio_numero': s.ejercicio_numero,
                    'mensaje': s.mensaje_usuario[:100] + '...' if s.mensaje_usuario and len(s.mensaje_usuario) > 100 else s.mensaje_usuario,
                    'sentiment_score': round(s.sentiment_score, 2) if s.sentiment_score else None,
                    'emocion': s.emocion
                }
                for s in sesiones if s  # Filtrar sesiones None
            ]
        }

        return jsonify({
            'status': 'success',
            'data': detalles
        })

    except Exception as e:
        print(f"[ADMIN API] Error en detalles: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@admin_bp.route('/api/usuario/<int:user_id>/marcar-revisado', methods=['POST'])
@admin_required
def marcar_revisado(user_id):
    """
    Marca la alerta del usuario como revisada
    """
    try:
        # Obtener última predicción
        ultima_pred = MLFeatures.query.filter_by(
            user_id=user_id
        ).order_by(desc(MLFeatures.fecha)).first()

        if ultima_pred:
            ultima_pred.alerta_admin = False
            db.session.commit()

        return jsonify({
            'status': 'success',
            'message': 'Usuario marcado como revisado'
        })

    except Exception as e:
        print(f"[ADMIN API] Error en marcar_revisado: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


# ==================== GESTIÓN DE USUARIOS - CRUD COMPLETO ====================

@admin_bp.route('/usuarios')
@admin_required
def usuarios_page():
    """Sirve la página de gestión de usuarios"""
    import os
    frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')
    return send_from_directory(frontend_dir, 'usuarios.html')

@admin_bp.route('/api/usuarios/gestion')
@admin_required
def listar_usuarios():
    """Lista todos los usuarios del sistema (READ)"""
    try:
        usuarios = Usuario.query.all()

        data = [{
            'id': user.id,
            'nombre': user.nombre,
            'email': user.email,
            'fecha_registro': user.fecha_registro.isoformat() if user.fecha_registro else None,
            'test_inicial_completado': user.test_inicial_completado,
            'puntaje_atencion_inicial': user.puntaje_atencion_inicial,
            'puntaje_claridad_inicial': user.puntaje_claridad_inicial,
            'puntaje_reparacion_inicial': user.puntaje_reparacion_inicial,
            'semana_actual': user.semana_actual,
            'sesiones_completadas': user.sesiones_completadas,
            'test_final_completado': user.test_final_completado,
            'puntaje_atencion_final': user.puntaje_atencion_final,
            'puntaje_claridad_final': user.puntaje_claridad_final,
            'puntaje_reparacion_final': user.puntaje_reparacion_final
        } for user in usuarios]

        return jsonify({'status': 'success', 'data': data})
    except Exception as e:
        print(f"[ADMIN API] Error en listar_usuarios: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@admin_bp.route('/api/usuarios/<int:user_id>/detalle')
@admin_required
def detalle_usuario(user_id):
    """Obtiene detalles de un usuario específico"""
    try:
        user = Usuario.query.get(user_id)
        if not user:
            return jsonify({'status': 'error', 'message': 'Usuario no encontrado'}), 404

        data = {
            'id': user.id, 'nombre': user.nombre, 'email': user.email,
            'test_inicial_completado': user.test_inicial_completado,
            'puntaje_atencion_inicial': user.puntaje_atencion_inicial,
            'puntaje_claridad_inicial': user.puntaje_claridad_inicial,
            'puntaje_reparacion_inicial': user.puntaje_reparacion_inicial,
            'semana_actual': user.semana_actual,
            'sesiones_completadas': user.sesiones_completadas,
            'test_final_completado': user.test_final_completado,
            'puntaje_atencion_final': user.puntaje_atencion_final,
            'puntaje_claridad_final': user.puntaje_claridad_final,
            'puntaje_reparacion_final': user.puntaje_reparacion_final
        }
        return jsonify({'status': 'success', 'data': data})
    except Exception as e:
        print(f"[ADMIN API] Error en detalle_usuario: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@admin_bp.route('/api/usuarios/crear', methods=['POST'])
@admin_required
def crear_usuario():
    """Crea un nuevo usuario (CREATE)"""
    try:
        import bcrypt
        data = request.json

        if not data.get('nombre') or not data.get('email') or not data.get('password'):
            return jsonify({'status': 'error', 'message': 'Nombre, email y contraseña son obligatorios'}), 400

        if Usuario.query.filter_by(email=data['email']).first():
            return jsonify({'status': 'error', 'message': 'El email ya está registrado'}), 400

        hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())

        nuevo_usuario = Usuario(
            nombre=data['nombre'], email=data['email'], password=hashed_password,
            test_inicial_completado=data.get('test_inicial_completado', 0),
            puntaje_atencion_inicial=data.get('puntaje_atencion_inicial'),
            puntaje_claridad_inicial=data.get('puntaje_claridad_inicial'),
            puntaje_reparacion_inicial=data.get('puntaje_reparacion_inicial'),
            semana_actual=data.get('semana_actual', 1),
            sesiones_completadas=data.get('sesiones_completadas', 0),
            test_final_completado=0
        )

        db.session.add(nuevo_usuario)
        db.session.commit()

        # Resetear secuencia en PostgreSQL (en SQLite no hace nada)
        reset_postgres_sequence('usuarios', 'id')

        return jsonify({'status': 'success', 'message': 'Usuario creado exitosamente', 'user_id': nuevo_usuario.id})
    except Exception as e:
        db.session.rollback()
        print(f"[ADMIN API] Error en crear_usuario: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@admin_bp.route('/api/usuarios/<int:user_id>/editar', methods=['PUT'])
@admin_required
def editar_usuario(user_id):
    """Edita un usuario existente (UPDATE)"""
    try:
        import bcrypt
        user = Usuario.query.get(user_id)
        if not user:
            return jsonify({'status': 'error', 'message': 'Usuario no encontrado'}), 404

        data = request.json

        if 'nombre' in data: user.nombre = data['nombre']
        if 'email' in data:
            if Usuario.query.filter(Usuario.email == data['email'], Usuario.id != user_id).first():
                return jsonify({'status': 'error', 'message': 'El email ya está en uso'}), 400
            user.email = data['email']
        if 'password' in data and data['password']:
            user.password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
        if 'test_inicial_completado' in data: user.test_inicial_completado = data['test_inicial_completado']
        if 'puntaje_atencion_inicial' in data: user.puntaje_atencion_inicial = data['puntaje_atencion_inicial']
        if 'puntaje_claridad_inicial' in data: user.puntaje_claridad_inicial = data['puntaje_claridad_inicial']
        if 'puntaje_reparacion_inicial' in data: user.puntaje_reparacion_inicial = data['puntaje_reparacion_inicial']
        if 'semana_actual' in data: user.semana_actual = data['semana_actual']
        if 'sesiones_completadas' in data: user.sesiones_completadas = data['sesiones_completadas']
        if 'test_final_completado' in data: user.test_final_completado = data['test_final_completado']

        db.session.commit()
        return jsonify({'status': 'success', 'message': 'Usuario actualizado exitosamente'})
    except Exception as e:
        db.session.rollback()
        print(f"[ADMIN API] Error en editar_usuario: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@admin_bp.route('/api/usuarios/<int:user_id>/eliminar', methods=['DELETE'])
@admin_required
def eliminar_usuario(user_id):
    """Elimina un usuario y todos sus datos relacionados (DELETE)"""
    try:
        user = Usuario.query.get(user_id)
        if not user:
            return jsonify({'status': 'error', 'message': 'Usuario no encontrado'}), 404

        Sesion.query.filter_by(user_id=user_id).delete()
        MLFeatures.query.filter_by(user_id=user_id).delete()
        TMMS.query.filter_by(user_id=user_id).delete()
        db.session.delete(user)
        db.session.commit()

        return jsonify({'status': 'success', 'message': 'Usuario eliminado exitosamente'})
    except Exception as e:
        db.session.rollback()
        print(f"[ADMIN API] Error en eliminar_usuario: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@admin_bp.route('/api/migrate-db', methods=['GET', 'POST'])
def migrate_database():
    """
    Endpoint de migración: Agrega columnas faltantes a la base de datos.
    Funciona en PostgreSQL Y SQLite.
    """
    try:
        cambios = []

        # Verificar si existe intensidad_emocional
        if db.engine.url.drivername == 'postgresql':
            check_intensidad = db.session.execute(text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name='sesiones' AND column_name='intensidad_emocional'
            """))

            if not check_intensidad.fetchone():
                db.session.execute(text('ALTER TABLE sesiones ADD COLUMN intensidad_emocional INTEGER'))
                cambios.append('✅ Agregada columna: intensidad_emocional')

            # Verificar si existe pensamiento_asociado
            check_pensamiento = db.session.execute(text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name='sesiones' AND column_name='pensamiento_asociado'
            """))

            if not check_pensamiento.fetchone():
                db.session.execute(text('ALTER TABLE sesiones ADD COLUMN pensamiento_asociado TEXT'))
                cambios.append('✅ Agregada columna: pensamiento_asociado')
        else:
            # SQLite: intentar agregar columnas (puede fallar si ya existen)
            try:
                db.session.execute(text('ALTER TABLE sesiones ADD COLUMN intensidad_emocional INTEGER'))
                cambios.append('✅ Agregada columna: intensidad_emocional')
            except:
                pass

            try:
                db.session.execute(text('ALTER TABLE sesiones ADD COLUMN pensamiento_asociado TEXT'))
                cambios.append('✅ Agregada columna: pensamiento_asociado')
            except:
                pass

        db.session.commit()

        if cambios:
            return jsonify({
                'status': 'success',
                'message': 'Base de datos migrada correctamente',
                'cambios': cambios
            })
        else:
            return jsonify({
                'status': 'success',
                'message': 'Base de datos ya estaba actualizada',
                'cambios': []
            })

    except Exception as e:
        db.session.rollback()
        print(f"[MIGRATE] Error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@admin_bp.route('/api/fix-sequences', methods=['POST', 'GET'])
def fix_sequences():
    """
    Endpoint de mantenimiento: Resetea todas las secuencias de PostgreSQL.
    Útil después de migrar datos o cuando hay errores de duplicate key.
    Solo funciona en PostgreSQL, en SQLite no hace nada.
    """
    try:
        if db.engine.url.drivername != 'postgresql':
            return jsonify({
                'status': 'info',
                'message': 'No es necesario en SQLite (maneja secuencias automáticamente)'
            })

        # Resetear secuencias de todas las tablas principales
        tablas_arregladas = []

        # Tabla usuarios
        if reset_postgres_sequence('usuarios', 'id'):
            tablas_arregladas.append('usuarios')

        # Tabla sesiones
        if reset_postgres_sequence('sesiones', 'id'):
            tablas_arregladas.append('sesiones')

        # Tabla evaluaciones (TMMS)
        if reset_postgres_sequence('evaluaciones', 'id'):
            tablas_arregladas.append('evaluaciones')

        # Tabla ml_features
        if reset_postgres_sequence('ml_features', 'id'):
            tablas_arregladas.append('ml_features')

        return jsonify({
            'status': 'success',
            'message': f'Secuencias reseteadas correctamente',
            'tablas': tablas_arregladas
        })

    except Exception as e:
        print(f"[ADMIN API] Error en fix_sequences: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@admin_bp.route('/api/usuarios/<int:user_id>/reset-tmms', methods=['POST'])
@admin_required
def reset_tmms_usuario(user_id):
    """
    Limpia completamente los datos TMMS de un usuario (inicial Y final).
    Útil cuando hay datos residuales o incorrectos.
    """
    try:
        # Verificar que el usuario existe
        user = Usuario.query.get(user_id)
        if not user:
            return jsonify({'status': 'error', 'message': 'Usuario no encontrado'}), 404

        # 1. Eliminar registros de la tabla evaluaciones
        TMMS.query.filter_by(user_id=user_id).delete()

        # 2. Resetear campos en la tabla usuarios
        user.test_inicial_completado = 0
        user.puntaje_atencion_inicial = None
        user.puntaje_claridad_inicial = None
        user.puntaje_reparacion_inicial = None
        user.test_final_completado = 0
        user.puntaje_atencion_final = None
        user.puntaje_claridad_final = None
        user.puntaje_reparacion_final = None

        db.session.commit()

        return jsonify({
            'status': 'success',
            'message': f'Datos TMMS del usuario {user.nombre} eliminados correctamente',
            'cambios': {
                'evaluaciones_eliminadas': 'Todas las evaluaciones TMMS',
                'test_inicial_completado': 0,
                'test_final_completado': 0,
                'puntajes_reseteados': True
            }
        })

    except Exception as e:
        db.session.rollback()
        print(f"[ADMIN API] Error en reset_tmms_usuario: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500
