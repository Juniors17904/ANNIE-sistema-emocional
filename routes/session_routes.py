"""
Rutas de Sesión - Orquestador Principal
Delega toda la lógica al ConversationEngine
ACTUALIZADO: Integración con Random Forest en tiempo real
"""
from flask import Blueprint, request, jsonify
from database.db import db, MLFeatures
from sqlalchemy import text
from datetime import datetime, timedelta
from services.conversation_engine import ConversationEngine
from services.feature_extractor import extraer_features_usuario

session_bp = Blueprint('session', __name__)

# Instanciar el motor de conversación UNA VEZ
conversation_engine = ConversationEngine()

@session_bp.route('/message', methods=['POST'])
def session_message():
    """
    Endpoint principal para manejar mensajes de sesión
    
    Flujo:
    1. Recibe mensaje del usuario
    2. Consulta historial de la sesión
    3. Delega procesamiento a ConversationEngine
    4. Guarda en base de datos
    5. Retorna respuesta
    """
    data = request.json
    user_id = data.get('user_id')
    mensaje = data.get('mensaje')
    sesion_personalizada = data.get('sesion_personalizada', 0)  # Nueva: sesión específica para admin
    
    if not user_id or not mensaje:
        return jsonify({"error": "Datos incompletos"}), 400
    
    try:
        # Determinar sesión a usar
        if sesion_personalizada > 0:
            # Modo admin: usar sesión específica
            sesion_numero = sesion_personalizada
            print(f"[ADMIN MODE] Usando sesión personalizada: {sesion_numero}")
        else:
            # Modo normal: calcular sesión según progreso
            result_progreso = db.session.execute(
                text('SELECT sesiones_completadas FROM usuarios WHERE id = :user_id'),
                {'user_id': user_id}
            )
            row_progreso = result_progreso.fetchone()
            sesiones_completadas = row_progreso[0] if row_progreso and row_progreso[0] else 0

            # La sesión actual es la siguiente a completar (completadas + 1)
            sesion_numero = sesiones_completadas + 1
            print(f"[SESIÓN] Usuario {user_id} → Sesión: {sesion_numero} (completadas: {sesiones_completadas})")
        
        # FIX: Usar UTC para compatibilidad SQLite + PostgreSQL
        # Calcular última hora (en vez de todo el día)
        ahora_utc = datetime.utcnow()
        hace_una_hora = ahora_utc - timedelta(hours=1)

        # Consultar historial de la ÚLTIMA HORA (EXCLUYENDO __INICIO__)
        result = db.session.execute(
            text('''SELECT COUNT(*) as total,
                   (SELECT fase FROM sesiones
                    WHERE usuario_id = :user_id
                    AND sesion_numero = :sesion
                    AND fecha >= :hace_una_hora
                    AND mensaje_usuario != '__INICIO__'
                    ORDER BY fecha DESC LIMIT 1) as ultima_fase,
                   MAX(ejercicio_numero) as ultimo_ejercicio,
                   MAX(emocion) as ultima_emocion,
                   MAX(intensidad_emocional) as ultima_intensidad
            FROM sesiones
            WHERE usuario_id = :user_id
            AND sesion_numero = :sesion
            AND fecha >= :hace_una_hora
            AND mensaje_usuario != '__INICIO__' '''),
            {
                'user_id': user_id,
                'sesion': sesion_numero,
                'hace_una_hora': hace_una_hora
            }
        )

        row = result.fetchone()
        mensajes_hoy = row[0]
        ultima_fase = row[1]
        ultimo_ejercicio = row[2] if row[2] else 0
        ultima_emocion = row[3]
        ultima_intensidad = row[4] if row[4] else None


        print(f"[DEBUG] Sesión: {sesion_numero}, Mensajes hoy: {mensajes_hoy}, Ultima fase: {ultima_fase}, Ultimo ejercicio: {ultimo_ejercicio}, Intensidad: {ultima_intensidad}")

        # Preparar contexto para ConversationEngine
        contexto = {
            'ultima_fase': ultima_fase,
            'ultimo_ejercicio': ultimo_ejercicio,
            'ultima_emocion': ultima_emocion,
            'intensidad': ultima_intensidad  # NUEVO
        }
        
        # DELEGAR TODO EL PROCESAMIENTO AL MOTOR DE CONVERSACIÓN
        resultado = conversation_engine.procesar_mensaje(
            mensaje=mensaje,
            sesion_numero=sesion_numero,
            num_mensaje=mensajes_hoy,
            contexto=contexto
        )

        # ==================== PREDICCIÓN RANDOM FOREST (INTELIGENTE) ====================
        # Generar predicción solo en momentos con información valiosa
        debe_generar_prediccion = False

        # Criterios para generar predicción:
        # 1. Tiene análisis de sentiment (mensaje emocional)
        if resultado.get('sentiment_score') is not None:
            debe_generar_prediccion = True
        # 2. Es un ejercicio (ejercicio_numero >= 1)
        elif resultado.get('ejercicio_numero', 0) >= 1:
            debe_generar_prediccion = True
        # 3. Es una fase importante (inicio, cierre, reflexión)
        elif resultado.get('fase') in ['inicio', 'empatia', 'cierre', 'completado']:
            debe_generar_prediccion = True
        # 4. Mensaje largo con contenido (>50 caracteres, no es confirmación)
        elif len(mensaje.strip()) > 50:
            debe_generar_prediccion = True

        if debe_generar_prediccion:
            try:
                # Si no hay sentiment_score, usar 0 como valor neutro
                sentiment_for_ml = resultado.get('sentiment_score')
                if sentiment_for_ml is None:
                    sentiment_for_ml = 0.0
                    resultado['sentiment_score'] = 0.0

                resultado = conversation_engine.aplicar_prediccion_riesgo(
                    user_id=user_id,
                    mensaje=mensaje,
                    sentiment_score=sentiment_for_ml,
                    respuesta_base=resultado,
                    db=db
                )
                print(f"[RF] ✅ Predicción generada: {resultado.get('rf_risk_level', 'N/A')} (fase: {resultado.get('fase')})")
            except Exception as e:
                print(f"[RF] Error en predicción (continuando sin RF): {e}")
        else:
            print(f"[RF] ⏭️ Predicción omitida (mensaje corto/confirmación, fase: {resultado.get('fase')})")

        # Guardar sesión en base de datos (FIX: usar UTC)
        # Intentar con todas las columnas, si falla, intentar sin intensidad/pensamiento
        try:
            if db.engine.url.drivername == 'postgresql':
                result_insert = db.session.execute(
                    text('''INSERT INTO sesiones (
                        usuario_id, sesion_numero, ejercicio_numero,
                        mensaje_usuario, respuesta_annie,
                        sentiment_score, risk_level, emocion, fase, fecha,
                        intensidad_emocional, pensamiento_asociado
                    ) VALUES (:user_id, :sesion, :ejercicio, :mensaje, :respuesta,
                              :score, :risk, :emocion, :fase, :fecha, :intensidad, :pensamiento)
                    RETURNING id'''),
                    {
                        'user_id': user_id,
                        'sesion': sesion_numero,
                        'ejercicio': resultado['ejercicio_numero'],
                        'mensaje': mensaje,
                        'respuesta': resultado['respuesta'],
                        'score': resultado.get('sentiment_score'),
                        'risk': resultado.get('risk_level'),
                        'emocion': resultado.get('emocion'),
                        'fase': resultado.get('fase'),
                        'fecha': datetime.utcnow(),
                        'intensidad': resultado.get('intensidad'),
                        'pensamiento': resultado.get('pensamiento')
                    }
                )
            else:
                result_insert = db.session.execute(
                    text('''INSERT INTO sesiones (
                        usuario_id, sesion_numero, ejercicio_numero,
                        mensaje_usuario, respuesta_annie,
                        sentiment_score, risk_level, emocion, fase, fecha,
                        intensidad_emocional, pensamiento_asociado
                    ) VALUES (:user_id, :sesion, :ejercicio, :mensaje, :respuesta,
                              :score, :risk, :emocion, :fase, :fecha, :intensidad, :pensamiento)'''),
                    {
                        'user_id': user_id,
                        'sesion': sesion_numero,
                        'ejercicio': resultado['ejercicio_numero'],
                        'mensaje': mensaje,
                        'respuesta': resultado['respuesta'],
                        'score': resultado.get('sentiment_score'),
                        'risk': resultado.get('risk_level'),
                        'emocion': resultado.get('emocion'),
                        'fase': resultado.get('fase'),
                        'fecha': datetime.utcnow(),
                        'intensidad': resultado.get('intensidad'),
                        'pensamiento': resultado.get('pensamiento')
                    }
                )
        except Exception as insert_error:
            # FALLBACK: Intentar sin intensidad_emocional y pensamiento_asociado
            print(f"[ERROR INSERT] Error con columnas nuevas, intentando sin ellas: {insert_error}")
            try:
                if db.engine.url.drivername == 'postgresql':
                    result_insert = db.session.execute(
                        text('''INSERT INTO sesiones (
                            usuario_id, sesion_numero, ejercicio_numero,
                            mensaje_usuario, respuesta_annie,
                            sentiment_score, risk_level, emocion, fase, fecha
                        ) VALUES (:user_id, :sesion, :ejercicio, :mensaje, :respuesta,
                                  :score, :risk, :emocion, :fase, :fecha)
                        RETURNING id'''),
                        {
                            'user_id': user_id,
                            'sesion': sesion_numero,
                            'ejercicio': resultado['ejercicio_numero'],
                            'mensaje': mensaje,
                            'respuesta': resultado['respuesta'],
                            'score': resultado.get('sentiment_score'),
                            'risk': resultado.get('risk_level'),
                            'emocion': resultado.get('emocion'),
                            'fase': resultado.get('fase'),
                            'fecha': datetime.utcnow()
                        }
                    )
                else:
                    result_insert = db.session.execute(
                        text('''INSERT INTO sesiones (
                            usuario_id, sesion_numero, ejercicio_numero,
                            mensaje_usuario, respuesta_annie,
                            sentiment_score, risk_level, emocion, fase, fecha
                        ) VALUES (:user_id, :sesion, :ejercicio, :mensaje, :respuesta,
                                  :score, :risk, :emocion, :fase, :fecha)'''),
                        {
                            'user_id': user_id,
                            'sesion': sesion_numero,
                            'ejercicio': resultado['ejercicio_numero'],
                            'mensaje': mensaje,
                            'respuesta': resultado['respuesta'],
                            'score': resultado.get('sentiment_score'),
                            'risk': resultado.get('risk_level'),
                            'emocion': resultado.get('emocion'),
                            'fase': resultado.get('fase'),
                            'fecha': datetime.utcnow()
                        }
                    )
                print("[FALLBACK] Inserción exitosa sin columnas intensidad/pensamiento")
            except Exception as fallback_error:
                print(f"[ERROR CRÍTICO] Fallo también el fallback: {fallback_error}")
                import traceback
                traceback.print_exc()
                raise

        # Obtener ID de la sesión recién insertada (compatible SQLite y PostgreSQL)
        try:
            if db.engine.url.drivername == 'postgresql':
                # PostgreSQL: obtener del RETURNING
                sesion_id = result_insert.fetchone()[0]
            else:
                # SQLite: usar last_insert_rowid()
                sesion_id = db.session.execute(text('SELECT last_insert_rowid()')).scalar()
        except Exception as e:
            print(f"[ERROR] No se pudo obtener sesion_id: {e}")
            # Intentar obtener el último ID de otra forma
            sesion_id = db.session.execute(
                text('SELECT MAX(id) FROM sesiones WHERE usuario_id = :user_id'),
                {'user_id': user_id}
            ).scalar()

        # Guardar features y predicción RF en ml_features SIEMPRE
        # Esto permite que los usuarios aparezcan en el panel admin
        if resultado.get('rf_risk_level'):  # Siempre debería existir ahora
            try:
                # Extraer features completos
                features = extraer_features_usuario(user_id, mensaje, resultado['sentiment_score'], db)

                if features:
                    ml_feature = MLFeatures(
                        user_id=user_id,
                        sesion_id=sesion_id,
                        tmms_atencion=features.get('tmms_atencion'),
                        tmms_claridad=features.get('tmms_claridad'),
                        tmms_reparacion=features.get('tmms_reparacion'),
                        sentiment_score=features.get('sentiment_score'),
                        sentiment_cambio=features.get('sentiment_cambio'),
                        sentiment_media_3d=features.get('sentiment_media_3d'),
                        sentiment_min_3d=features.get('sentiment_min_3d'),
                        sentiment_deterioro_3d=features.get('sentiment_deterioro_3d'),
                        longitud_mensaje=features.get('longitud_mensaje'),
                        longitud_cambio=features.get('longitud_cambio'),
                        longitud_media_3d=features.get('longitud_media_3d'),
                        palabras_crisis=features.get('palabras_crisis'),
                        palabras_crisis_sum_3d=features.get('palabras_crisis_sum_3d'),
                        sesiones_completadas=features.get('sesiones_completadas'),
                        dias_sin_conectar=features.get('dias_sin_conectar'),
                        respuestas_cortas_consecutivas=features.get('respuestas_cortas_consecutivas'),
                        dia=features.get('dia'),
                        rf_risk_level=resultado.get('rf_risk_level'),
                        rf_probability=resultado.get('rf_probability'),
                        rf_action=resultado.get('rf_action'),
                        alerta_admin=resultado.get('alerta_admin', False)
                    )
                    db.session.add(ml_feature)
                    print(f"[RF] Features guardados en ml_features")
            except Exception as e:
                print(f"[RF] Error guardando features: {e}")

        db.session.commit()


        # DEBUG: Verificar si se guardó
        verificar = db.session.execute(
            text('SELECT COUNT(*) FROM sesiones WHERE usuario_id = :user_id AND fecha >= :hace_una_hora'),
            {
                'user_id': user_id,
                'hace_una_hora': hace_una_hora
            }
        ).scalar()
        print(f"[GUARDADO] Total mensajes en última hora: {verificar}")

        # ==================== ACTUALIZAR CONTADOR DE SESIONES COMPLETADAS ====================
        # Si la fase es "completado", incrementar el contador en la tabla usuarios
        sesiones_completadas_count = 0
        if resultado.get('fase') == 'completado':
            try:
                # Incrementar contador
                db.session.execute(
                    text('UPDATE usuarios SET sesiones_completadas = sesiones_completadas + 1 WHERE id = :user_id'),
                    {'user_id': user_id}
                )
                db.session.commit()

                # Obtener el valor actualizado
                sesiones_completadas_count = db.session.execute(
                    text('SELECT sesiones_completadas FROM usuarios WHERE id = :user_id'),
                    {'user_id': user_id}
                ).scalar()

                print(f"[SESIÓN COMPLETADA] Usuario {user_id} ahora tiene {sesiones_completadas_count} sesiones completadas")

                # ==================== MENSAJE ESPECIAL AL COMPLETAR SESIÓN 8 ====================
                if sesiones_completadas_count == 8:
                    print(f"[PROGRAMA COMPLETADO] Usuario {user_id} completó las 8 sesiones!")
                    # Agregar mensaje especial de finalización
                    mensaje_finalizacion = """

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

¡Lo lograste! Completaste las 8 sesiones.

Es un momento para celebrar. Hiciste un trabajo increíble.

Ahora viene la última parte: el Test TMMS-24 Final.

¿Recuerdas el test que hiciste al inicio? Este es igual, pero ahora
veremos cuánto creciste en estas 4 semanas.

Tus respuestas sinceras son clave para medir tu progreso real.

Tómate tu tiempo. No hay prisa.

¿Comenzamos con el test final?

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""
                    resultado['respuesta'] += mensaje_finalizacion

            except Exception as e:
                print(f"[ERROR] No se pudo actualizar sesiones_completadas: {e}")
                db.session.rollback()
        else:
            # Obtener el valor actual sin incrementar
            sesiones_completadas_count = db.session.execute(
                text('SELECT sesiones_completadas FROM usuarios WHERE id = :user_id'),
                {'user_id': user_id}
            ).scalar() or 0


        # Retornar respuesta con datos adicionales para el frontend
        return jsonify({
            "respuesta": resultado['respuesta'],
            "fase": resultado['fase'],  # Agregar fase para detectar completado
            "sesion_numero": sesion_numero,  # Agregar número de sesión
            "sesiones_completadas": sesiones_completadas_count,
            "programa_completado": sesiones_completadas_count == 8  # Flag para frontend
        }), 200
        
    except Exception as e:
        db.session.rollback()
        print(f"[ERROR] Error en session_message: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor"}), 500


@session_bp.route('/history', methods=['GET'])
def session_history():
    """
    Endpoint para obtener el historial de mensajes de hoy
    Permite al frontend cargar mensajes anteriores al recargar la página
    """
    user_id = request.args.get('user_id')

    if not user_id:
        return jsonify({"error": "user_id requerido"}), 400

    try:
        # Calcular última hora (en vez de todo el día)
        ahora_utc = datetime.utcnow()
        hace_una_hora = ahora_utc - timedelta(hours=1)

        # Obtener mensajes de la última hora (excluyendo __INICIO__)
        result = db.session.execute(
            text('''SELECT mensaje_usuario, respuesta_annie, fecha, fase
                FROM sesiones
                WHERE usuario_id = :user_id
                AND fecha >= :hace_una_hora
                AND mensaje_usuario != '__INICIO__'
                ORDER BY fecha ASC'''),
            {
                'user_id': user_id,
                'hace_una_hora': hace_una_hora
            }
        )

        mensajes = []
        ultima_fase = None
        for row in result:
            # row[2] puede ser string (SQLite) o datetime (PostgreSQL)
            fecha_iso = None
            if row[2]:
                if isinstance(row[2], str):
                    fecha_iso = row[2]  # Ya es string
                else:
                    fecha_iso = row[2].isoformat()  # Convertir datetime a string

            mensajes.append({
                'usuario': row[0],
                'annie': row[1],
                'fecha': fecha_iso
            })

            # Guardar la última fase
            if row[3]:
                ultima_fase = row[3]

        return jsonify({
            "mensajes": mensajes,
            "total": len(mensajes),
            "sesion_completada": ultima_fase == 'completado'
        }), 200

    except Exception as e:
        print(f"[ERROR] Error en session_history: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor"}), 500


@session_bp.route('/reset', methods=['POST'])
def session_reset():
    """
    Endpoint para resetear la sesión actual del usuario
    Borra los mensajes de la última hora de la sesión actual
    """
    data = request.json
    user_id = data.get('user_id')
    sesion_numero = data.get('sesion_numero', 1)

    if not user_id:
        return jsonify({"error": "user_id requerido"}), 400

    try:
        # Calcular última hora
        ahora_utc = datetime.utcnow()
        hace_una_hora = ahora_utc - timedelta(hours=1)

        # PRIMERO: Borrar ml_features relacionados (evitar foreign key constraint)
        db.session.execute(
            text('''DELETE FROM ml_features
                WHERE sesion_id IN (
                    SELECT id FROM sesiones
                    WHERE usuario_id = :user_id
                    AND sesion_numero = :sesion
                    AND fecha >= :hace_una_hora
                )'''),
            {
                'user_id': user_id,
                'sesion': sesion_numero,
                'hace_una_hora': hace_una_hora
            }
        )

        # SEGUNDO: Borrar mensajes de la última hora de esta sesión
        result = db.session.execute(
            text('''DELETE FROM sesiones
                WHERE usuario_id = :user_id
                AND sesion_numero = :sesion
                AND fecha >= :hace_una_hora'''),
            {
                'user_id': user_id,
                'sesion': sesion_numero,
                'hace_una_hora': hace_una_hora
            }
        )

        db.session.commit()

        mensajes_borrados = result.rowcount
        print(f"[RESET] Usuario {user_id} - Sesión {sesion_numero}: {mensajes_borrados} mensajes borrados")

        return jsonify({
            "status": "success",
            "message": "Sesión reseteada correctamente",
            "mensajes_borrados": mensajes_borrados
        }), 200

    except Exception as e:
        db.session.rollback()
        print(f"[ERROR] Error en session_reset: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor"}), 500