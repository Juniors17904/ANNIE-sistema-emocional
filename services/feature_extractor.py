"""
Extractor de Features para Random Forest
Calcula todos los features necesarios desde la base de datos
"""
from datetime import datetime, timedelta
from database.db import Mensaje, Usuario, TMMS, Sesion

def extraer_features_usuario(user_id, mensaje_actual, sentiment_score, db):
    """
    Extrae todos los features necesarios para el modelo RF

    Args:
        user_id: ID del usuario
        mensaje_actual: Texto del mensaje actual
        sentiment_score: Score de sentiment del mensaje actual
        db: Instancia de base de datos

    Returns:
        dict: Features listos para el modelo
    """

    # Obtener usuario
    usuario = Usuario.query.get(user_id)
    if not usuario:
        return None

    # Obtener TMMS-24 scores
    tmms = TMMS.query.filter_by(user_id=user_id).first()
    if tmms:
        tmms_atencion = tmms.atencion_score
        tmms_claridad = tmms.claridad_score
        tmms_reparacion = tmms.reparacion_score
    else:
        # Valores por defecto si no tiene TMMS
        tmms_atencion = 24  # Media
        tmms_claridad = 24
        tmms_reparacion = 24

    # Obtener mensajes de los últimos 7 días
    hace_7_dias = datetime.now() - timedelta(days=7)
    mensajes_recientes = Sesion.query.filter(
        Sesion.user_id == user_id,
        Sesion.fecha >= hace_7_dias
    ).order_by(Sesion.fecha.desc()).all()

    # Calcular sentiment_media_3d, sentiment_min_3d
    sentiments_3d = []
    for msg in mensajes_recientes[:3]:  # Últimos 3 mensajes
        if msg and msg.sentiment_score is not None:
            sentiments_3d.append(msg.sentiment_score)

    if sentiments_3d:
        sentiment_media_3d = sum(sentiments_3d) / len(sentiments_3d)
        sentiment_min_3d = min(sentiments_3d)
    else:
        sentiment_media_3d = sentiment_score
        sentiment_min_3d = sentiment_score

    # Calcular sentiment_cambio (diferencia con mensaje anterior)
    if len(mensajes_recientes) >= 2 and mensajes_recientes[1] and mensajes_recientes[1].sentiment_score is not None:
        sentiment_cambio = sentiment_score - mensajes_recientes[1].sentiment_score
    else:
        sentiment_cambio = 0.0

    # Calcular sentiment_deterioro_3d (diferencia entre actual y hace 3 mensajes)
    if len(mensajes_recientes) >= 4 and mensajes_recientes[3] and mensajes_recientes[3].sentiment_score is not None:
        sentiment_deterioro_3d = sentiment_score - mensajes_recientes[3].sentiment_score
    else:
        sentiment_deterioro_3d = 0.0

    # Calcular longitud de mensaje
    longitud_mensaje = len(mensaje_actual)

    # Calcular longitud_cambio
    if len(mensajes_recientes) >= 1 and mensajes_recientes[0] and mensajes_recientes[0].mensaje_usuario:
        longitud_anterior = len(mensajes_recientes[0].mensaje_usuario)
        longitud_cambio = longitud_mensaje - longitud_anterior
    else:
        longitud_cambio = 0

    # Calcular longitud_media_3d
    longitudes_3d = [len(msg.mensaje_usuario) for msg in mensajes_recientes[:3] if msg and msg.mensaje_usuario]
    if longitudes_3d:
        longitud_media_3d = sum(longitudes_3d) / len(longitudes_3d)
    else:
        longitud_media_3d = longitud_mensaje

    # Detectar palabras de crisis
    palabras_crisis_lista = [
        'suicidio', 'suicidarme', 'matarme', 'morir', 'muerte',
        'acabar con todo', 'no quiero vivir', 'quiero morir',
        'terminar con esto', 'ya no aguanto'
    ]
    mensaje_lower = mensaje_actual.lower()
    palabras_crisis = sum(1 for palabra in palabras_crisis_lista if palabra in mensaje_lower)

    # palabras_crisis_sum_3d (últimos 3 mensajes)
    palabras_crisis_sum_3d = palabras_crisis
    for msg in mensajes_recientes[:2]:
        if msg and msg.mensaje_usuario:
            msg_lower = msg.mensaje_usuario.lower()
            palabras_crisis_sum_3d += sum(1 for palabra in palabras_crisis_lista if palabra in msg_lower)

    # Sesiones completadas
    sesiones_completadas = usuario.sesiones_completadas

    # Días desde última sesión (usar tabla Sesion)
    sesiones_db = Sesion.query.filter_by(user_id=user_id).order_by(Sesion.fecha.desc()).all()
    if sesiones_db and sesiones_db[0] and sesiones_db[0].fecha:
        ultima_sesion = sesiones_db[0]
        dias_sin_conectar = (datetime.now() - ultima_sesion.fecha).days
    else:
        dias_sin_conectar = 0

    # Respuestas cortas consecutivas (< 15 caracteres)
    respuestas_cortas = 0
    for msg in mensajes_recientes[:5]:  # Últimos 5 mensajes
        if msg and msg.mensaje_usuario and len(msg.mensaje_usuario) < 15:
            respuestas_cortas += 1
        else:
            break  # Se rompe la racha

    respuestas_cortas_consecutivas = respuestas_cortas

    # Día (simulado: número de mensajes del usuario)
    dia = len(mensajes_recientes) + 1

    # Construir diccionario de features
    features = {
        'tmms_atencion': tmms_atencion,
        'tmms_claridad': tmms_claridad,
        'tmms_reparacion': tmms_reparacion,
        'sentiment_score': sentiment_score,
        'sentiment_cambio': sentiment_cambio,
        'sentiment_media_3d': sentiment_media_3d,
        'sentiment_min_3d': sentiment_min_3d,
        'sentiment_deterioro_3d': sentiment_deterioro_3d,
        'longitud_mensaje': longitud_mensaje,
        'longitud_cambio': longitud_cambio,
        'longitud_media_3d': longitud_media_3d,
        'palabras_crisis': palabras_crisis,
        'palabras_crisis_sum_3d': palabras_crisis_sum_3d,
        'sesiones_completadas': sesiones_completadas,
        'dias_sin_conectar': dias_sin_conectar,
        'respuestas_cortas_consecutivas': respuestas_cortas_consecutivas,
        'dia': dia
    }

    return features
